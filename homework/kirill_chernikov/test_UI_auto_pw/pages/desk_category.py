from locators.desk_category import (inactive_steel_legs_checkbox, active_steel_legs_checkbox,
                                    product_cards, search_input, price_range_right_thumb_parent,
                                    price_range_right_thumb, product_cards_prices)
from pages.base_page import BasePage
from playwright.sync_api import expect


class DeskCategory(BasePage):
    page_path = '/shop/category/desks-1'

    def find_steel_checkbox(self):
        return self.page.get_by_role("checkbox", name="Steel Steel")

    def find_all_product_cards(self):
        return self.find_all(product_cards)

    def find_search_input(self):
        return self.find(search_input)

    def get_right_thumb_center(self):
        selector = price_range_right_thumb_parent
        sliders = self.page.locator(selector)
        diagnostics = []
        cdp = self.page.context.new_cdp_session(self.page)
        try:
            document = cdp.send("DOM.getDocument", {"depth": -1, "pierce": True})
            host_ids = cdp.send("DOM.querySelectorAll", {
                "nodeId": document["root"]["nodeId"],
                "selector": selector,
            })["nodeIds"]
            for index, host_id in enumerate(host_ids):
                slider = sliders.nth(index)
                if not slider.is_visible():
                    diagnostics.append(f"input {index}: hidden")
                    continue
                slider.scroll_into_view_if_needed(timeout=3_000)
                host = cdp.send("DOM.describeNode", {"nodeId": host_id})["node"]
                shadow_root = next(
                    (root for root in host.get("shadowRoots", [])
                     if root.get("shadowRootType") == "user-agent"),
                    None,
                )
                if shadow_root is None:
                    diagnostics.append(f"input {index}: no native shadow root")
                    continue
                thumb_id = cdp.send("DOM.querySelector", {
                    "nodeId": shadow_root["nodeId"],
                    "selector": price_range_right_thumb,
                })["nodeId"]
                if not thumb_id:
                    diagnostics.append(f"input {index}: no native thumb")
                    continue
                quads = cdp.send("DOM.getContentQuads", {"nodeId": thumb_id})["quads"]
                if not quads:
                    diagnostics.append(f"input {index}: native thumb has no geometry")
                    continue
                quad = quads[0]
                x = sum(quad[::2]) / 4
                y = sum(quad[1::2]) / 4
                hit = slider.evaluate(
                    """(input, [x, y]) => {
                        const element = input.ownerDocument.elementFromPoint(x, y);
                        return {
                            matches: element === input,
                            target: element?.outerHTML.slice(0, 160) ?? "outside viewport",
                        };
                    }""",
                    [x, y],
                )
                if hit["matches"]:
                    return slider, x, y
                diagnostics.append(f"input {index} at ({x:.1f}, {y:.1f}): {hit['target']}")
        finally:
            cdp.detach()

        details = "; ".join(diagnostics) or "no matching inputs"
        raise RuntimeError(f"No right price thumb can receive a mouse press: {details}")

    def drag_right_thumb(self, target_price: float):

        slider, x, y = self.get_right_thumb_center()
        current_price = float(slider.input_value())
        if current_price <= target_price:
            return

        in_range = False

        mouse = self.page.mouse
        mouse.move(x, y)
        mouse.down()
        while not in_range:
            x = max(0, x - 50)
            mouse.move(x, y, steps=10)
            current_price = float(slider.input_value())
            in_range = self.check_if_is_in_range('right', current_price, target_price)

        with self.page.expect_event("load"):
            mouse.up()

    def check_if_is_in_range(self, tumbler_position, current_point, goal_point):
        """проверка входа позиции тумблера в нужный диапазон"""
        match tumbler_position:
            case "right":
                # двигаемся справа налево
                if current_point > goal_point:
                    return False
                else:
                    return True
            case "left":
                # двигаемся слева направо
                if current_point < goal_point:
                    return False
                else:
                    return True
            case _:
                raise ValueError('Недопустимая позиция для тумблера. '
                                 'Допустимы:"right" или "left"')

    def get_product_card_processed_prices(self):
        prices = self.find_all(product_cards_prices)
        assert len(prices) > 0, "couldn't find any product card prices"
        return [float(price.text_content().replace(',', '')) for price in prices]

    def assert_len(self, data, expected_len):
        assert len(data) == expected_len, (f"Data length does not match expected length. "
                                           f"Exepected '{expected_len}' got '{len(data)}'")

    def assert_elements_text(self, expected_text, collection: list):
        if not collection:
            raise ValueError("Data collection cannot be empty")

        for element in collection:
            expect(element).to_contain_text(expected_text)

    def assert_price_less(self, target_price, prices: list):
        if not prices:
            raise ValueError("Data collection cannot be empty.")

        for price in prices:
            assert price < target_price, f'price={price}, target_price={target_price}'

    def execute_search(self, text):
        search = self.find(search_input)
        search.fill(text)
        search.press('Enter')

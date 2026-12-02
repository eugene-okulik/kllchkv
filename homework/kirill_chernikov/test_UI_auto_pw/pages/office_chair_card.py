from locators.office_chair_card import (card_add_to_cart_button,
                                        successful_add_to_cart_tag,
                                        added_product_and_amount_tag, remove_one_button, selected_quantity,
                                        terms_and_conditions_link)
from pages.base_page import BasePage

from playwright.sync_api import expect


class OfficeChairCard(BasePage):
    page_path = '/shop/furn-7777-office-chair-5'

    def add_to_cart(self):
        add_to_cart = self.find(card_add_to_cart_button)
        add_to_cart.click()

    def assert_successful_add_to_cart(self):
        add_to_cart_text = self.find(successful_add_to_cart_tag)
        expect(add_to_cart_text).to_contain_text('Item(s) added to your cart',
                                                 timeout=10_000)

    def assert_amount_add_to_cart(self, amount):
        amount_text = self.find(added_product_and_amount_tag)
        expect(amount_text).to_have_text(f'{amount} x Office Chair', timeout=10_000)

    def decrease_amount_by_one(self):
        self.find(remove_one_button).click()

    def assert_selected_quantity(self, expected_quantity):
        quantity_element = self.find(selected_quantity)
        expect(quantity_element).to_have_value(expected_quantity)

    def open_terms_and_conditions(self):
        self.find(terms_and_conditions_link).click()

        with self.page.expect_event("load"):
            header_element = self.find('h1')
            expect(header_element).to_have_text(
                'STANDARD TERMS AND CONDITIONS OF SALE', timeout=20_000
            )

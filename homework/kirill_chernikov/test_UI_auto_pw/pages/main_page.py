from playwright.sync_api import expect

from pages.base_page import BasePage
from locators.main_page import add_to_cart_buttons, continue_shopping_button, my_cart_quantity_element


class MainPage(BasePage):
    def open_page(self):
        # переопределение родительского метода; у главной страницы только хост
        self.page.goto(f'{self.base_url}')

    def add_first_product_to_cart(self):
        add_to_cart_elements = self.find_all(add_to_cart_buttons)
        if len(add_to_cart_elements) == 0:
            raise ValueError("Couldn't find any add to cart elements")

        first_product = add_to_cart_elements[0]
        first_product.click()

        close_button = self.find(continue_shopping_button)
        close_button.click()

        quantity_elements = self.find_all(my_cart_quantity_element)

        expect(
            quantity_elements[0], "SETUP BEFORE TEST:"
                              "Expect to have > 0 products in the cart"
        ).not_to_have_text('0')

        print('Successfully added first product to cart')

import pytest

from playwright.sync_api import Page

from pages.cart import Cart
from pages.desk_category import DeskCategory
from pages.main_page import MainPage
from pages.office_chair_card import OfficeChairCard


@pytest.fixture
def desk_category_page(page: Page):
    return DeskCategory(page)


@pytest.fixture
def desk_cart_page(page: Page):
    return Cart(page)


@pytest.fixture
def main_page(page: Page):
    return MainPage(page)


@pytest.fixture
def prepare_cart(main_page):
    main_page.open_page()
    main_page.add_first_product_to_cart()


@pytest.fixture
def office_chair_card(page: Page):
    return OfficeChairCard(page)

from typing import List

from playwright.sync_api import Page, Locator, TimeoutError as PwTimeoutError


class BasePage:
    base_url = 'http://testshop.qa-practice.com'
    page_path = None

    def __init__(self, page: Page):
        self.page = page

    def open_page(self):
        if self.page_path:
            self.page.goto(f'{self.base_url}{self.page_path}', timeout=60_000)
            self.wait_until_window_is_ready()
        else:
            raise ValueError('Required "page_path" parameter is missing')

    def find(self, locator) -> Locator:
        return self.page.locator(locator)

    def find_all(self, locator) -> List[Locator]:
        return self.page.locator(locator).all()

    def wait_until_window_is_ready(self):
        """
        метод ожидает загрузки odoo обработчиков

        некоторые элементы страниц, например чекбоксы или строка поиска, работают в связке
        с обработчиками из odoo. до момента, пока браузер не подгрузит эти обработчики,
        автоматические редиректы на новые страницы (добавление query параметров, например,
        при фильтрации по чекбоксам) работать не будут
        """
        try:
            self.page.wait_for_function(
                "() => Boolean(window.odoo?.__WOWL_DEBUG__?.root)",
                timeout=30_000,
            )
        except PwTimeoutError as e:
            e.add_note("Couldn't initialize core elements of the app. Timeout exceeded")
            raise

    def wait_until_reload_after_click(self, element):
        with self.page.expect_event("load"):
            element.click()

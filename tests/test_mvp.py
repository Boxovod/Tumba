"""Автоматические проверки целостности данных и MVP-сценариев Tumba (S-16)."""
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class TestTumbaMVP(unittest.TestCase):
    """Проверка демо-данных, комплаенса 152-ФЗ и наличия модулей Итераций 1–3."""

    def test_products_catalog_integrity(self):
        """Проверка S-15 и риска R-10: >= 8 товаров, положительные цены, валидные URL."""
        products = json.loads((ROOT / "data" / "products.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(products), 8, "В каталоге должно быть не менее 8 товаров")
        for item in products:
            self.assertTrue(item.get("title"), f"Пустое название товара: {item}")
            self.assertGreater(item.get("price", 0), 0, f"Некорректная цена: {item}")
            self.assertTrue(str(item.get("image", "")).startswith("http"), f"Битый URL фото: {item}")
            self.assertTrue(item.get("dimensions"), f"Не указаны габариты: {item}")

    def test_users_roles_and_152fz(self):
        """Проверка S-06 и S-12: наличие покупателя с согласием 152-ФЗ и роли администратора."""
        users = json.loads((ROOT / "data" / "users.json").read_text(encoding="utf-8"))
        emails = {u["email"]: u for u in users}
        self.assertIn("demo@tumba.ru", emails)
        self.assertIn("admin@tumba.ru", emails)
        self.assertEqual(emails["admin@tumba.ru"].get("role"), "admin")
        for user in users:
            consent = user.get("consent152fz", {})
            self.assertTrue(consent.get("granted"), f"Отсутствует согласие 152-ФЗ у {user['email']}")

    def test_frontend_mvp_elements(self):
        """Проверка наличия ключевых элементов интерфейса в static/index.html и static/app.js."""
        html = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
        js = (ROOT / "static" / "app.js").read_text(encoding="utf-8")

        for element_id in (
            "products-grid",
            "categories-nav",
            "reg-consent-152fz",
            "policy-modal-backdrop",
            "consent-modal-backdrop",
            "admin-btn",
            "admin-modal-backdrop",
            "admin-product-form",
        ):
            self.assertIn(element_id, html, f"Не найден элемент #{element_id} в index.html")

        for symbol in (
            "openAdminPanel",
            "saveAdminProduct",
            "editAdminProduct",
            "resetDemoProducts",
            "handleRegister",
            "submitOrder",
        ):
            self.assertIn(symbol, js, f"Не найдена функция {symbol} в app.js")

    def test_release_acceptance_docs(self):
        """Проверка S-20: наличие и непустота приёмочных материалов Итерации 4."""
        for doc_name in (
            "Инструкция администратора.md",
            "Акт сдачи-приемки работ.md",
            "Отчёт по Итерации 4.md",
            "Журнал изменений (Change Log) проекта Tumba — Итерация 4.md",
        ):
            doc_path = ROOT / doc_name
            self.assertTrue(doc_path.exists(), f"Отсутствует приёмочный документ: {doc_name}")
            self.assertGreater(len(doc_path.read_text(encoding="utf-8").strip()), 100)


if __name__ == "__main__":
    unittest.main()

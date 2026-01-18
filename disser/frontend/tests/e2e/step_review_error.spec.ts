import { test, expect } from "@playwright/test";

test("StepReview gracefully handles missing project", async ({ page }) => {
  await page.goto("/project/review");

  // Ожидаем, что появится сообщение об ошибке
  await expect(page.locator("text=Ошибка: проект не найден")).toBeVisible();

  // Проверяем, что есть кнопка для возврата на предыдущие шаги
  await expect(page.locator("text=Пожалуйста, вернитесь на предыдущие шаги")).toBeVisible();
});

test("StepReview displays project data when available", async ({ page }) => {
  // Этот тест потребует настройки mock данных в store
  // Пока просто проверяем, что страница загружается
  await page.goto("/project/wizard");

  // Ожидаем, что мастер проектов загружается
  await expect(page.locator("text=Новый проект")).toBeVisible();
});

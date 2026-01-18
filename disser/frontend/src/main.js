// Простая версия без импортов
document.getElementById('root').innerHTML = `
  <div style="padding: 20px; font-family: Arial;">
    <h1 style="color: #2563eb; margin-bottom: 20px;">Планирование КРТ</h1>

    <div style="
      background-color: white;
      border: 1px solid #e5e7eb;
      border-radius: 8px;
      padding: 20px;
      margin-bottom: 20px;
    ">
      <h2 style="font-size: 24px; margin-bottom: 10px;">Добро пожаловать</h2>
      <p style="color: #6b7280; margin-bottom: 15px;">
        Система интеллектуального планирования комплексного развития территорий
      </p>
      <p style="color: #6b7280; margin-bottom: 20px;">
        Создавайте проекты, вводите параметры и получайте автоматические расчёты
        финансовых показателей: NPV, IRR, ROI и Payback period.
      </p>
      <div style="display: flex; gap: 10px;">
        <a href="/project/input" style="
          background-color: #2563eb;
          color: white;
          padding: 10px 15px;
          border-radius: 5px;
          text-decoration: none;
        ">Создать новый проект</a>
        <a href="/projects" style="
          background-color: #f3f4f6;
          color: #374151;
          padding: 10px 15px;
          border-radius: 5px;
          text-decoration: none;
          border: 1px solid #d1d5db;
        ">Открыть проект</a>
      </div>
    </div>
  </div>
`;

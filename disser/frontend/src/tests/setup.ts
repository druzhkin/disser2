import '@testing-library/jest-dom';

// Mock для Vite env
Object.defineProperty(window, 'import', {
  value: {
    meta: {
      env: {
        VITE_API_BASE: 'http://localhost:8001/api'
      }
    }
  }
});

// Очистка sessionStorage перед каждым тестом
beforeEach(() => {
  sessionStorage.clear();
  localStorage.clear();
});

// Очистка после каждого теста
afterEach(() => {
  sessionStorage.clear();
  localStorage.clear();
});

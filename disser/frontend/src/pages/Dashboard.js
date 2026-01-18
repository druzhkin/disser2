import React from 'react';

export default function Dashboard() {
  return React.createElement('div', { style: { padding: '20px', fontFamily: 'Arial' } },
    React.createElement('h1', { style: { color: '#2563eb', marginBottom: '20px' } }, 'Планирование КРТ'),
    React.createElement('div', {
      style: {
        backgroundColor: 'white',
        border: '1px solid #e5e7eb',
        borderRadius: '8px',
        padding: '20px',
        marginBottom: '20px'
      }
    },
      React.createElement('h2', { style: { fontSize: '24px', marginBottom: '10px' } }, 'Добро пожаловать'),
      React.createElement('p', { style: { color: '#6b7280', marginBottom: '15px' } },
        'Система интеллектуального планирования комплексного развития территорий'
      ),
      React.createElement('p', { style: { color: '#6b7280', marginBottom: '20px' } },
        'Создавайте проекты, вводите параметры и получайте автоматические расчёты финансовых показателей: NPV, IRR, ROI и Payback period.'
      ),
      React.createElement('div', { style: { display: 'flex', gap: '10px' } },
        React.createElement('a', {
          href: '/project/input',
          style: {
            backgroundColor: '#2563eb',
            color: 'white',
            padding: '10px 15px',
            borderRadius: '5px',
            textDecoration: 'none'
          }
        }, 'Создать новый проект'),
        React.createElement('a', {
          href: '/projects',
          style: {
            backgroundColor: '#f3f4f6',
            color: '#374151',
            padding: '10px 15px',
            borderRadius: '5px',
            textDecoration: 'none',
            border: '1px solid #d1d5db'
          }
        }, 'Открыть проект')
      )
    )
  );
}

import { Outlet } from 'react-router-dom';

export default function Shell() {
  return (
    <div style={{ minHeight: '100vh', backgroundColor: '#f9fafb' }}>
      <header style={{ backgroundColor: 'white', borderBottom: '1px solid #e5e7eb' }}>
        <div style={{ maxWidth: '1200px', margin: '0 auto', padding: '0 1rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', height: '4rem' }}>
            <h1 style={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#111827' }}>
              КРТ Планирование
            </h1>
          </div>
        </div>
      </header>
      <div style={{ display: 'flex' }}>
        <nav style={{ width: '16rem', backgroundColor: 'white', borderRight: '1px solid #e5e7eb' }}>
          <div style={{ padding: '1.5rem 1rem' }}>
            <div>
              <a href="/" style={{ display: 'flex', alignItems: 'center', padding: '0.5rem', borderRadius: '0.375rem', textDecoration: 'none', color: '#374151' }}>
                Главная
              </a>
            </div>
          </div>
        </nav>
        <main style={{ flex: 1, padding: '1.5rem' }}>
          <Outlet />
        </main>
      </div>
    </div>
  );
}

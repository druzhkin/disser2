import { Link, useLocation } from 'react-router-dom';
import { Home, Calculator, BarChart3, FolderOpen, Map, Network, TrendingUp, DollarSign } from 'lucide-react';
import { cn } from '@/lib/utils';

const navigation = [
  { name: 'Главная', href: '/', icon: Home },
  { name: 'Новый проект', href: '/project/input', icon: Calculator },
  { name: 'Результаты', href: '/project/results', icon: BarChart3 },
  { name: 'Оптимизация площадей', href: '/balance-optimization', icon: TrendingUp },
  { name: 'Финансовая модель', href: '/financial-model', icon: DollarSign },
  { name: 'Проекты', href: '/projects', icon: FolderOpen },
  { name: 'Карта', href: '/map', icon: Map },
  { name: 'Онтология', href: '/ontology', icon: Network },
];

export default function Sidebar() {
  const location = useLocation();

  return (
    <div className="w-64 bg-white shadow-sm border-r">
      <nav className="mt-8 px-4">
        <div className="space-y-1">
          {navigation.map((item) => {
            const isActive = location.pathname === item.href;
            return (
              <Link
                key={item.name}
                to={item.href}
                className={cn(
                  'group flex items-center px-2 py-2 text-sm font-medium rounded-md transition-colors',
                  isActive
                    ? 'bg-blue-50 text-blue-700 border-r-2 border-blue-700'
                    : 'text-gray-700 hover:text-blue-700 hover:bg-gray-50'
                )}
              >
                <item.icon
                  className={cn(
                    'mr-3 h-5 w-5 flex-shrink-0',
                    isActive ? 'text-blue-500' : 'text-gray-400 group-hover:text-blue-500'
                  )}
                />
                {item.name}
              </Link>
            );
          })}
        </div>
      </nav>
    </div>
  );
}

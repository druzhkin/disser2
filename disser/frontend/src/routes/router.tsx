import { createBrowserRouter } from 'react-router-dom';
import Shell from '@/components/layout/Shell';
import DashboardPage from '@/pages/Dashboard/DashboardPage';
import ProjectsPage from '@/pages/Projects/ProjectsPage';
import ProjectWizardPage from '@/pages/ProjectWizard/ProjectWizardPage';
import ResultsPage from '@/pages/Results/ResultsPage';
import BalanceOptimizationPage from '@/pages/BalanceOptimization/BalanceOptimizationPage';
import FinancialModelPage from '@/pages/FinancialModel/FinancialModelPage';
import MapPage from '@/pages/Maps/MapPage';

export const router = createBrowserRouter([
  {
    path: '/',
    element: <Shell />,
    children: [
      {
        index: true,
        element: <DashboardPage />,
      },
      {
        path: 'projects',
        element: <ProjectsPage />,
      },
      {
        path: 'project/input',
        element: <ProjectWizardPage />,
      },
      {
        path: 'project/wizard',
        element: <ProjectWizardPage />,
      },
      {
        path: 'project/results',
        element: <ResultsPage />,
      },
      {
        path: 'results',
        element: <ResultsPage />,
      },
      {
        path: 'optimization',
        element: <BalanceOptimizationPage />,
      },
      {
        path: 'balance-optimization',
        element: <BalanceOptimizationPage />,
      },
      {
        path: 'financial-model',
        element: <FinancialModelPage />,
      },
      {
        path: 'map',
        element: <MapPage />,
      },
    ],
  },
]);

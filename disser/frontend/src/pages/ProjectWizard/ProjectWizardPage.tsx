import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { ErrorBoundary } from 'react-error-boundary';
import { useProjectStore } from '../../app/store/projectStore';
import StepSite from './steps/StepSite';
import StepStructure from './steps/StepStructure';
import StepPrices from './steps/StepPrices';
import StepCosts from './steps/StepCosts';
import StepCalendar from './steps/StepCalendar';
import StepFinance from './steps/StepFinance';
import StepAHP from './steps/StepAHP';
import StepOntology from './steps/StepOntology';
import StepReview from './steps/StepReview';

const steps = [
  { id: 'site', title: 'Участок', component: StepSite },
  { id: 'structure', title: 'Структура', component: StepStructure },
  { id: 'prices', title: 'Цены', component: StepPrices },
  { id: 'costs', title: 'Затраты', component: StepCosts },
  { id: 'calendar', title: 'Календарь', component: StepCalendar },
  { id: 'finance', title: 'Финансы', component: StepFinance },
  { id: 'ahp', title: 'МАИ', component: StepAHP },
  { id: 'ontology', title: 'Онтология', component: StepOntology },
  { id: 'review', title: 'Обзор', component: StepReview },
];

function ErrorFallback({ error }: { error: Error }) {
  return (
    <div className="p-8 bg-red-50 border border-red-300 rounded-lg">
      <h2 className="text-xl font-semibold text-red-600 mb-2">
        Ошибка при загрузке шага
      </h2>
      <pre className="text-sm text-gray-700">{error.message}</pre>
      <button
        className="mt-4 px-4 py-2 bg-blue-600 text-white rounded"
        onClick={() => window.location.reload()}
      >
        Перезагрузить страницу
      </button>
    </div>
  );
}

export default function ProjectWizardPage() {
  const [currentStep, setCurrentStep] = useState(0);
  const navigate = useNavigate();
  const { project, setSite, setStructure, setPrices, setCosts, setCalendar, setFinance, setAHP } = useProjectStore();

  // Логируем загруженные данные проекта
  useEffect(() => {
    console.log('🧙 ProjectWizardPage: загружен project из store:', {
      site: project?.site,
      structure: project?.structure,
      prices: project?.prices,
      costs: project?.costs,
      calendar: project?.calendar,
      finance: project?.finance,
    });
  }, [project]);

  const nextStep = () => {
    if (currentStep < steps.length - 1) {
      setCurrentStep(currentStep + 1);
    }
  };

  const prevStep = () => {
    if (currentStep > 0) {
      setCurrentStep(currentStep - 1);
    }
  };

  const goToStep = (stepIndex: number) => {
    setCurrentStep(stepIndex);
  };

  const handleStepData = (stepId: string, data: any) => {
    switch (stepId) {
      case 'site':
        setSite(data);
        break;
      case 'structure':
        setStructure(data);
        break;
      case 'prices':
        setPrices(data);
        break;
      case 'costs':
        setCosts(data);
        break;
      case 'calendar':
        setCalendar(data);
        break;
      case 'finance':
        setFinance(data);
        break;
      case 'ahp':
        setAHP(data);
        break;
    }
  };

  const CurrentStepComponent = steps[currentStep].component;

  return (
    <ErrorBoundary FallbackComponent={ErrorFallback}>
      <div className="max-w-4xl mx-auto py-8 px-4 sm:px-6 lg:px-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Новый проект</h1>
        <p className="text-gray-600">Заполните параметры проекта поэтапно</p>
      </div>

      {/* Прогресс бар */}
      <div className="mb-8">
        <div className="flex items-center justify-between">
          {steps.map((step, index) => (
            <div key={step.id} className="flex items-center">
              <div
                className={`flex items-center justify-center w-8 h-8 rounded-full text-sm font-medium ${
                  index <= currentStep
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-200 text-gray-600'
                }`}
                onClick={() => goToStep(index)}
                style={{ cursor: index <= currentStep ? 'pointer' : 'default' }}
              >
                {index + 1}
              </div>
              {index < steps.length - 1 && (
                <div
                  className={`flex-1 h-1 mx-4 ${
                    index < currentStep ? 'bg-blue-600' : 'bg-gray-200'
                  }`}
                />
              )}
            </div>
          ))}
        </div>
        <div className="flex justify-between mt-2">
          {steps.map((step, index) => (
            <span
              key={step.id}
              className={`text-xs ${
                index === currentStep ? 'text-blue-600 font-medium' : 'text-gray-500'
              }`}
            >
              {step.title}
            </span>
          ))}
        </div>
      </div>

      {/* Текущий шаг */}
      <div className="bg-white shadow rounded-lg p-6">
        <CurrentStepComponent
          onDataChange={(data) => handleStepData(steps[currentStep].id, data)}
          initialData={project}
        />
      </div>

      {/* Навигация */}
      <div className="flex justify-between mt-8">
        <button
          onClick={prevStep}
          disabled={currentStep === 0}
          className="px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          Назад
        </button>

        <div className="text-sm text-gray-500">
          Шаг {currentStep + 1} из {steps.length}
        </div>

        <button
          onClick={nextStep}
          disabled={currentStep === steps.length - 1}
          className="px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          Далее
        </button>
      </div>
      </div>
    </ErrorBoundary>
  );
}

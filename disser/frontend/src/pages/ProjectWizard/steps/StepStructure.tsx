import React, { useState, useEffect } from 'react';
import { useProjectStore } from '../../../app/store/projectStore';
import { StructureBlock } from '../../../services/contracts';

export default function StepStructure() {
  const { project, setStructure } = useProjectStore();
  const [blocks, setBlocks] = useState<StructureBlock[]>(project?.structure || []);

  // Обновляем blocks при изменении project.structure
  useEffect(() => {
    console.log('🔄 StepStructure: обновление из store', project?.structure);
    if (project?.structure) {
      setBlocks(project.structure);
    }
  }, [project?.structure]);

  const addBlock = (code: StructureBlock['code']) => {
    const newBlock: StructureBlock = {
      code,
      areaM2: code === 'МАШИНОМЕСТА' ? undefined : 0,
      qtyUnits: code === 'МАШИНОМЕСТА' ? 0 : undefined,
      notes: ''
    };
    const updated = [...blocks, newBlock];
    setBlocks(updated);
    setStructure(updated);
  };

  const updateBlock = (index: number, updates: Partial<StructureBlock>) => {
    const updated = blocks.map((block, i) =>
      i === index ? { ...block, ...updates } : block
    );
    setBlocks(updated);
    setStructure(updated);
  };

  const removeBlock = (index: number) => {
    const updated = blocks.filter((_, i) => i !== index);
    setBlocks(updated);
    setStructure(updated);
  };

  const autoCalculateStructure = () => {
    // Рассчитываем по нормативам (70% жильё, 10% коммерция, 20% соцобъекты)
    const areaGa = project?.site?.areaGa || 0;
    const densityM2PerHa = project?.site?.densityM2PerHa || 0;
    const totalGFA = areaGa * densityM2PerHa / 10000;
    
    const calculatedBlocks: StructureBlock[] = [
      {
        code: 'ЖИЛЬЕ',
        areaM2: Math.round(totalGFA * 0.70),
        notes: 'Жилая застройка (70% от GFA)'
      },
      {
        code: 'КОММЕРЦИЯ',
        areaM2: Math.round(totalGFA * 0.10),
        notes: 'Торговые помещения (10% от GFA)'
      },
      {
        code: 'СОЦОБЪЕКТЫ',
        areaM2: Math.round(totalGFA * 0.20),
        notes: 'Детский сад, школа (20% от GFA)'
      }
    ];
    
    setBlocks(calculatedBlocks);
    setStructure(calculatedBlocks);
  };

  const totalGBA = blocks.reduce((sum, block) => sum + (block.areaM2 || 0), 0);
  const maxGBA = (project?.site?.areaGa || 0) * (project?.site?.densityM2PerHa || 0) / 10000;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Структура застройки</h2>
        <p className="text-gray-600">
          Определите состав объектов на участке
        </p>
      </div>

      {/* Автоматический расчёт */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="font-medium text-blue-900 mb-1">Автоматический расчёт</h3>
            <p className="text-sm text-blue-700">
              Рассчитать структуру на основе площади участка ({(project?.site?.areaGa || 0).toFixed(1)} га) 
              и плотности ({(project?.site?.densityM2PerHa || 0).toLocaleString()} м²/га)
            </p>
          </div>
          <button
            onClick={autoCalculateStructure}
            disabled={!project?.site?.areaGa || !project?.site?.densityM2PerHa}
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors disabled:bg-gray-300 disabled:cursor-not-allowed whitespace-nowrap"
          >
            🧮 Рассчитать автоматически
          </button>
        </div>
      </div>

      {/* Кнопки добавления */}
      <div>
        <h3 className="text-sm font-medium text-gray-700 mb-2">Или добавьте блоки вручную:</h3>
        <div className="flex flex-wrap gap-2">
          {(['ЖИЛЬЕ', 'КОММЕРЦИЯ', 'СОЦОБЪЕКТЫ', 'АППАРТАМЕНТЫ', 'МАШИНОМЕСТА'] as const).map((code) => (
            <button
              key={code}
              onClick={() => addBlock(code)}
              className="px-3 py-2 bg-blue-600 text-white text-sm rounded hover:bg-blue-700 transition-colors"
            >
              + {code}
            </button>
          ))}
        </div>
      </div>

      {/* Сводка */}
      <div className="bg-gray-50 p-4 rounded-lg">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <span className="text-sm text-gray-600">Общая площадь (GBA):</span>
            <span className="ml-2 font-medium">{totalGBA.toLocaleString()} м²</span>
          </div>
          <div>
            <span className="text-sm text-gray-600">Максимальная:</span>
            <span className={`ml-2 font-medium ${totalGBA > maxGBA ? 'text-red-600' : 'text-green-600'}`}>
              {maxGBA.toLocaleString()} м²
            </span>
          </div>
        </div>
        {totalGBA > maxGBA && (
          <div className="mt-2 text-sm text-red-600">
            ⚠️ Превышение максимальной плотности застройки
          </div>
        )}
      </div>

      {/* Таблица блоков */}
      {blocks.length > 0 && (
        <div className="space-y-3">
          {blocks.map((block, index) => (
            <div key={index} className="border rounded-lg p-4 bg-white">
              <div className="flex justify-between items-center mb-3">
                <h3 className="font-medium">{block.code}</h3>
                <button
                  onClick={() => removeBlock(index)}
                  className="text-red-600 hover:text-red-800"
                >
                  ✕
                </button>
              </div>

              <div className="grid grid-cols-2 gap-4">
                {block.code === 'МАШИНОМЕСТА' ? (
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Количество мест
                    </label>
                    <input
                      type="number"
                      value={block.qtyUnits || 0}
                      onChange={(e) => updateBlock(index, { qtyUnits: Number(e.target.value) })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                ) : (
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Площадь, м²
                    </label>
                    <input
                      type="number"
                      value={block.areaM2 || 0}
                      onChange={(e) => updateBlock(index, { areaM2: Number(e.target.value) })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                )}

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Примечания
                  </label>
                  <input
                    type="text"
                    value={block.notes || ''}
                    onChange={(e) => updateBlock(index, { notes: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    placeholder="Дополнительная информация"
                  />
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {blocks.length === 0 && (
        <div className="text-center py-8 text-gray-500">
          Добавьте блоки застройки, нажав на кнопки выше
        </div>
      )}
    </div>
  );
}

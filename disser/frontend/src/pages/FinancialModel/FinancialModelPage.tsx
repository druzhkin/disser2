import React, { useState, useEffect } from 'react';
import { Card, Statistic, Row, Col, Spin, Form, Input, Button, Table, Modal, message } from 'antd';
import { ArrowUpOutlined, ArrowDownOutlined, LineChartOutlined, BarChartOutlined } from '@ant-design/icons';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { api } from '@/api/client';

interface KPI {
  net_profit: number;
  irr: number;
  npv: number;
  llcr: number;
}

interface FinancialData {
  kpi: KPI;
  revenue: {
    total: number;
    by_period: number[];
  };
  capex: {
    total: number;
    by_period: number[];
  };
  net_profit_by_period: number[];
}

export default function FinancialModelPage() {
  const [data, setData] = useState<FinancialData | null>(null);
  const [loading, setLoading] = useState(true);
  const [recalculateModal, setRecalculateModal] = useState(false);
  const [form] = Form.useForm();
  const [recalculateLoading, setRecalculateLoading] = useState(false);

  // Загрузить данные при монтировании
  useEffect(() => {
    loadFinancialModel();
  }, []);

  const loadFinancialModel = async () => {
    try {
      setLoading(true);
      const response = await api.get('/api/fm/all');
      setData(response.data);
    } catch (error) {
      console.error('Failed to load financial model:', error);
      message.error('Ошибка загрузки финансовой модели');
    } finally {
      setLoading(false);
    }
  };

  const handleRecalculate = async (values: any) => {
    try {
      setRecalculateLoading(true);

      // Преобразовать значения в формат {cell_ref: value}
      const inputs: { [key: string]: number } = {};
      Object.entries(values).forEach(([key, value]) => {
        if (value !== undefined && value !== null && value !== '') {
          inputs[key] = Number(value);
        }
      });

      const response = await api.post('/api/fm/recalculate', { inputs });
      setData(response.data);
      setRecalculateModal(false);
      form.resetFields();
      message.success('Финансовая модель пересчитана');
    } catch (error) {
      console.error('Failed to recalculate:', error);
      message.error('Ошибка пересчета финансовой модели');
    } finally {
      setRecalculateLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-screen">
        <Spin size="large" />
      </div>
    );
  }

  if (!data) {
    return (
      <div className="p-8">
        <Card>
          <p className="text-red-600">Ошибка: финансовая модель не загружена</p>
        </Card>
      </div>
    );
  }

  // Подготовить данные для графиков
  const chartData = data.revenue.by_period.map((revenue, index) => ({
    period: `Q${(index % 4) + 1} ${2026 + Math.floor(index / 4)}`,
    revenue: revenue / 1e6, // Миллиарды
    capex: Math.abs(data.capex.by_period[index]) / 1e6,
    cashflow: (revenue + data.capex.by_period[index]) / 1e6,
  }));

  // Таблица показателей
  const kpiTableData = [
    {
      key: '1',
      metric: 'Чистая прибыль',
      value: (data.kpi.net_profit / 1e9).toFixed(2),
      unit: 'млрд ₽',
    },
    {
      key: '2',
      metric: 'NPV',
      value: (data.kpi.npv / 1e9).toFixed(2),
      unit: 'млрд ₽',
    },
    {
      key: '3',
      metric: 'IRR (годовая)',
      value: (data.kpi.irr * 100).toFixed(2),
      unit: '%',
    },
    {
      key: '4',
      metric: 'LLCR',
      value: data.kpi.llcr.toFixed(2),
      unit: 'раз',
    },
  ];

  const kpiColumns = [
    {
      title: 'Показатель',
      dataIndex: 'metric',
      key: 'metric',
    },
    {
      title: 'Значение',
      dataIndex: 'value',
      key: 'value',
      render: (text: string) => <span className="font-bold">{text}</span>,
    },
    {
      title: 'Единица',
      dataIndex: 'unit',
      key: 'unit',
    },
  ];

  return (
    <div className="p-8 bg-gray-50 min-h-screen">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Заголовок */}
        <div className="flex justify-between items-center">
          <h1 className="text-3xl font-bold text-gray-900">Финансовая модель проекта</h1>
          <Button
            type="primary"
            size="large"
            onClick={() => setRecalculateModal(true)}
          >
            Пересчитать параметры
          </Button>
        </div>

        {/* KPI Cards */}
        <Row gutter={[16, 16]}>
          <Col xs={24} sm={12} md={6}>
            <Card className="shadow-sm">
              <Statistic
                title="Чистая прибыль"
                value={data.kpi.net_profit / 1e9}
                precision={2}
                suffix="млрд ₽"
                prefix={<LineChartOutlined className="mr-2" />}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card className="shadow-sm">
              <Statistic
                title="NPV"
                value={data.kpi.npv / 1e9}
                precision={2}
                suffix="млрд ₽"
                prefix={data.kpi.npv > 0 ? <ArrowUpOutlined className="text-green-600" /> : <ArrowDownOutlined className="text-red-600" />}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card className="shadow-sm">
              <Statistic
                title="IRR (годовая)"
                value={data.kpi.irr * 100}
                precision={2}
                suffix="%"
                prefix={<BarChartOutlined className="mr-2" />}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card className="shadow-sm">
              <Statistic
                title="LLCR"
                value={data.kpi.llcr}
                precision={2}
              />
            </Card>
          </Col>
        </Row>

        {/* Таблица KPI */}
        <Card title="Финансовые показатели" className="shadow-sm">
          <Table
            columns={kpiColumns}
            dataSource={kpiTableData}
            pagination={false}
            bordered
          />
        </Card>

        {/* Графики */}
        <Row gutter={[16, 16]}>
          <Col xs={24} lg={12}>
            <Card title="Доходы и затраты по периодам" className="shadow-sm">
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="period" />
                  <YAxis label={{ value: 'млн ₽', angle: -90, position: 'insideLeft' }} />
                  <Tooltip
                    formatter={(value: number) => value.toFixed(2)}
                    labelFormatter={(label) => `${label} млн ₽`}
                  />
                  <Legend />
                  <Bar dataKey="revenue" fill="#8884d8" name="Доходы" />
                  <Bar dataKey="capex" fill="#82ca9d" name="Затраты" />
                </BarChart>
              </ResponsiveContainer>
            </Card>
          </Col>
          <Col xs={24} lg={12}>
            <Card title="Кассовый поток по периодам" className="shadow-sm">
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="period" />
                  <YAxis label={{ value: 'млн ₽', angle: -90, position: 'insideLeft' }} />
                  <Tooltip
                    formatter={(value: number) => value.toFixed(2)}
                    labelFormatter={(label) => `${label} млн ₽`}
                  />
                  <Legend />
                  <Line
                    type="monotone"
                    dataKey="cashflow"
                    stroke="#ff7300"
                    name="Чистый кассовый поток"
                    strokeWidth={2}
                  />
                </LineChart>
              </ResponsiveContainer>
            </Card>
          </Col>
        </Row>

        {/* Итоги */}
        <Row gutter={[16, 16]}>
          <Col xs={24} sm={12}>
            <Card title="Суммарные показатели" className="shadow-sm">
              <div className="space-y-4">
                <div className="flex justify-between">
                  <span>Общие доходы:</span>
                  <span className="font-bold">{(data.revenue.total / 1e9).toFixed(2)} млрд ₽</span>
                </div>
                <div className="flex justify-between">
                  <span>Общие затраты:</span>
                  <span className="font-bold">{(Math.abs(data.capex.total) / 1e9).toFixed(2)} млрд ₽</span>
                </div>
                <div className="flex justify-between text-lg border-t pt-4">
                  <span>Чистая прибыль:</span>
                  <span className={`font-bold ${data.kpi.net_profit > 0 ? 'text-green-600' : 'text-red-600'}`}>
                    {(data.kpi.net_profit / 1e9).toFixed(2)} млрд ₽
                  </span>
                </div>
              </div>
            </Card>
          </Col>
          <Col xs={24} sm={12}>
            <Card title="Основные метрики" className="shadow-sm">
              <div className="space-y-4">
                <div className="flex justify-between">
                  <span>Количество периодов:</span>
                  <span className="font-bold">{data.revenue.by_period.length}</span>
                </div>
                <div className="flex justify-between">
                  <span>Средний доход за период:</span>
                  <span className="font-bold">{(data.revenue.total / data.revenue.by_period.length / 1e6).toFixed(2)} млн ₽</span>
                </div>
                <div className="flex justify-between">
                  <span>Средние затраты за период:</span>
                  <span className="font-bold">{(Math.abs(data.capex.total) / data.capex.by_period.length / 1e6).toFixed(2)} млн ₽</span>
                </div>
              </div>
            </Card>
          </Col>
        </Row>
      </div>

      {/* Modal для пересчета */}
      <Modal
        title="Пересчитать финансовую модель"
        open={recalculateModal}
        onCancel={() => setRecalculateModal(false)}
        footer={null}
        width={500}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleRecalculate}
        >
          <Form.Item
            label="Ячейка Excel (например, G19)"
            name="cell_ref"
            placeholder="G19"
          >
            <Input placeholder="Номер ячейки" />
          </Form.Item>

          <Form.Item
            label="Новое значение"
            name="value"
            type="number"
          >
            <Input type="number" placeholder="Число" />
          </Form.Item>

          <div className="flex gap-3 justify-end">
            <Button onClick={() => setRecalculateModal(false)}>
              Отмена
            </Button>
            <Button
              type="primary"
              htmlType="submit"
              loading={recalculateLoading}
            >
              Пересчитать
            </Button>
          </div>
        </Form>
      </Modal>
    </div>
  );
}


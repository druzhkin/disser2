import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { formatCurrency } from '@/lib/utils';

interface CapexChartProps {
  data: Array<{ period: number; capex: number }>;
}

export default function CapexChart({ data }: CapexChartProps) {
  return (
    <div className="w-full h-80">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis
            dataKey="period"
            label={{ value: 'Период', position: 'insideBottom', offset: -5 }}
          />
          <YAxis
            tickFormatter={(value) => formatCurrency(value)}
            label={{ value: 'CAPEX', angle: -90, position: 'insideLeft' }}
          />
          <Tooltip
            formatter={(value: number) => [formatCurrency(value), 'CAPEX']}
            labelFormatter={(label) => `Период ${label}`}
          />
          <Bar
            dataKey="capex"
            fill="#ef4444"
            radius={[4, 4, 0, 0]}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

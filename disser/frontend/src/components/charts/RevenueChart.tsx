import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { formatCurrency } from '@/lib/utils';

interface RevenueChartProps {
  data: Array<{ period: number; revenue: number }>;
}

export default function RevenueChart({ data }: RevenueChartProps) {
  return (
    <div className="w-full h-80">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis
            dataKey="period"
            label={{ value: 'Период', position: 'insideBottom', offset: -5 }}
          />
          <YAxis
            tickFormatter={(value) => formatCurrency(value)}
            label={{ value: 'Выручка', angle: -90, position: 'insideLeft' }}
          />
          <Tooltip
            formatter={(value: number) => [formatCurrency(value), 'Выручка']}
            labelFormatter={(label) => `Период ${label}`}
          />
          <Line
            type="monotone"
            dataKey="revenue"
            stroke="#22c55e"
            strokeWidth={2}
            dot={{ r: 4 }}
            activeDot={{ r: 6 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

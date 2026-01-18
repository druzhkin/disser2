import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { formatCurrency } from '@/lib/utils';

interface FCFChartProps {
  data: Array<{ period: number; fcf: number }>;
}

export default function FCFChart({ data }: FCFChartProps) {
  return (
    <div className="w-full h-80">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis
            dataKey="period"
            label={{ value: 'Период', position: 'insideBottom', offset: -5 }}
          />
          <YAxis
            tickFormatter={(value) => formatCurrency(value)}
            label={{ value: 'FCF', angle: -90, position: 'insideLeft' }}
          />
          <Tooltip
            formatter={(value: number) => [formatCurrency(value), 'FCF']}
            labelFormatter={(label) => `Период ${label}`}
          />
          <Area
            type="monotone"
            dataKey="fcf"
            stroke="#8b5cf6"
            fill="url(#fcfGradient)"
            strokeWidth={2}
          />
          <defs>
            <linearGradient id="fcfGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.8}/>
              <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0.1}/>
            </linearGradient>
          </defs>
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}

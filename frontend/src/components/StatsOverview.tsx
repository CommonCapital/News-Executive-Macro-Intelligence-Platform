import React from 'react';
import { ShieldAlert, TrendingUp, FileText } from 'lucide-react';
import type { AnalyticsStats } from '../types';

interface StatsOverviewProps {
  stats: AnalyticsStats | null;
}

export const StatsOverview: React.FC<StatsOverviewProps> = ({ stats }) => {
  if (!stats) return null;



  return (
    <div className="dashboard-grid">
      <div className="stat-card glass-panel">
        <div className="stat-header">
          <span>Geopolitical Risk Gauge</span>
          <ShieldAlert size={20} color="var(--accent-navy)" />
        </div>
        <div className="stat-value">
          {stats.geopolitical_risk_index.toFixed(1)}%
        </div>
        <div className="risk-gauge">
          <div
            className="risk-fill"
            style={{
              width: `${stats.geopolitical_risk_index}%`,
              backgroundColor: 'var(--accent-navy)',
            }}
          />
        </div>
      </div>

      <div className="stat-card glass-panel">
        <div className="stat-header">
          <span>Global Market Mood</span>
          <TrendingUp size={20} color="var(--accent-navy)" />
        </div>
        <div className="stat-value">
          {stats.market_mood > 0 ? `+${stats.market_mood.toFixed(1)}` : stats.market_mood.toFixed(1)} pts
        </div>
        <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
          Based on real-time NLP sentiment extraction
        </div>
      </div>

      <div className="stat-card glass-panel">
        <div className="stat-header">
          <span>Monitored Intelligence Items</span>
          <FileText size={20} color="var(--accent-navy)" />
        </div>
        <div className="stat-value">
          {stats.total_articles}
        </div>
        <div style={{ display: 'flex', gap: 10, fontSize: '0.8rem', color: 'var(--text-muted)' }}>
          <span>Geo: {stats.category_distribution?.geopolitics || 0}</span>
          <span>Econ: {stats.category_distribution?.geoeconomics || 0}</span>
          <span>Market: {stats.category_distribution?.market || 0}</span>
        </div>
      </div>
    </div>
  );
};

import React from 'react';
import { Search, Filter } from 'lucide-react';
import type { FilterState } from '../types';

interface CategoryTabsProps {
  filters: FilterState;
  onUpdateFilter: (key: keyof FilterState, value: any) => void;
}

export const CategoryTabs: React.FC<CategoryTabsProps> = ({ filters, onUpdateFilter }) => {
  const categories: FilterState['category'][] = ['All', 'geopolitics', 'geoeconomics', 'market'];

  return (
    <div className="filter-bar glass-panel">
      <div className="tabs">
        {categories.map((cat) => (
          <button
            key={cat}
            onClick={() => onUpdateFilter('category', cat)}
            className={`tab-btn ${filters.category === cat ? 'active' : ''}`}
          >
            {cat === 'All' ? 'Global Overview' : cat.charAt(0).toUpperCase() + cat.slice(1)}
          </button>
        ))}
      </div>

      <div className="filter-controls">
        <div className="search-box">
          <Search size={18} className="search-icon" />
          <input
            type="text"
            placeholder="Search keywords, entities, summaries..."
            value={filters.search}
            onChange={(e) => onUpdateFilter('search', e.target.value)}
            className="search-input"
          />
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <Filter size={16} color="var(--text-muted)" />
          <select
            value={filters.sentiment}
            onChange={(e) => onUpdateFilter('sentiment', e.target.value)}
            className="select-box"
          >
            <option value="All">All Sentiment</option>
            <option value="Bullish">Bullish / Positive</option>
            <option value="Bearish">Bearish / Negative</option>
            <option value="Neutral">Neutral</option>
          </select>

          <select
            value={filters.impact_level}
            onChange={(e) => onUpdateFilter('impact_level', e.target.value)}
            className="select-box"
          >
            <option value="All">All Impact</option>
            <option value="High">High Impact</option>
            <option value="Medium">Medium Impact</option>
            <option value="Low">Low Impact</option>
          </select>
        </div>
      </div>
    </div>
  );
};

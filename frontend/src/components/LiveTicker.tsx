import React from 'react';
import { AlertCircle, Clock } from 'lucide-react';
import { formatDistanceToNow } from 'date-fns';
import type { Article } from '../types';

interface LiveTickerProps {
  articles: Article[];
  onSelectArticle: (article: Article) => void;
}

export const LiveTicker: React.FC<LiveTickerProps> = ({ articles, onSelectArticle }) => {
  const highImpactArticles = articles.filter((art) => art.impact_level === 'High').slice(0, 8);

  if (highImpactArticles.length === 0) return null;

  return (
    <div className="ticker-wrapper">
      <div className="ticker-label">
        <AlertCircle size={16} />
        Breaking Alerts
      </div>

      <div className="ticker-content">
        {highImpactArticles.concat(highImpactArticles).map((art, idx) => (
          <div
            key={`${art.id}-${idx}`}
            onClick={() => onSelectArticle(art)}
            className="ticker-item"
          >
            <span className={`badge badge-${art.sentiment.toLowerCase()}`}>
              {art.sentiment}
            </span>
            <span>{art.title}</span>
            <span className="ticker-time">
              <Clock size={12} style={{ display: 'inline', marginRight: 4 }} />
              {formatDistanceToNow(new Date(art.published_at), { addSuffix: true })}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
};

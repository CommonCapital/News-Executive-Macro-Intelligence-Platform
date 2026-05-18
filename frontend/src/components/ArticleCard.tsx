import React from 'react';
import { Bookmark, ExternalLink, Eye, Clock, Zap } from 'lucide-react';
import { formatDistanceToNow } from 'date-fns';
import type { Article } from '../types';

interface ArticleCardProps {
  article: Article;
  onBookmark: (id: number) => void;
  onSelect: (article: Article) => void;
}

export const ArticleCard: React.FC<ArticleCardProps> = ({ article, onBookmark, onSelect }) => {
  return (
    <div className="article-card glass-panel">
      <div>
        <div className="article-meta" style={{ marginBottom: 16 }}>
          <div style={{ display: 'flex', gap: 8 }}>
            <span className={`badge badge-${article.category}`}>
              {article.category}
            </span>
            <span className={`badge badge-${article.sentiment.toLowerCase()}`}>
              {article.sentiment}
            </span>
            {article.impact_level === 'High' && (
              <span className="badge" style={{ background: '#be123c', color: '#fff' }}>
                <Zap size={10} fill="#fff" /> High Impact
              </span>
            )}
          </div>

          <button
            onClick={() => onBookmark(article.id)}
            className="btn-icon"
            title={article.is_bookmarked ? 'Remove Bookmark' : 'Bookmark Article'}
          >
            <Bookmark size={16} fill={article.is_bookmarked ? '#6366f1' : 'none'} color={article.is_bookmarked ? '#6366f1' : 'var(--text-muted)'} />
          </button>
        </div>

        <h3 onClick={() => onSelect(article)} className="article-title">
          {article.title}
        </h3>

        <p className="article-summary" style={{ marginTop: 12 }}>
          {article.summary}
        </p>

        {article.entity_list && article.entity_list.length > 0 && (
          <div className="entities-tags">
            {article.entity_list.map((ent, idx) => (
              <span key={`${ent}-${idx}`} className="entity-tag">
                #{ent}
              </span>
            ))}
          </div>
        )}
      </div>

      <div className="article-footer">
        <div className="article-source">
          <span>{article.source}</span>
          <span style={{ color: 'var(--border-color)' }}>•</span>
          <span style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
            <Clock size={12} />
            {formatDistanceToNow(new Date(article.published_at), { addSuffix: true })}
          </span>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <span style={{ display: 'flex', alignItems: 'center', gap: 4, fontSize: '0.8rem', color: 'var(--text-dim)' }}>
            <Eye size={14} /> {article.views}
          </span>
          <a
            href={article.url}
            target="_blank"
            rel="noopener noreferrer"
            className="btn-icon"
            style={{ width: 32, height: 32 }}
            title="Read Full Source"
          >
            <ExternalLink size={14} />
          </a>
        </div>
      </div>
    </div>
  );
};

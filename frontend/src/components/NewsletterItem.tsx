import React from 'react';
import { ExternalLink, Bookmark, ShieldCheck, Zap } from 'lucide-react';
import type { Article } from '../types';

interface NewsletterItemProps {
  article: Article;
  onBookmark: (id: number) => void;
  onSelect: (article: Article) => void;
}

export const NewsletterItem: React.FC<NewsletterItemProps> = ({ article, onBookmark, onSelect }) => {
  const parts = (article.full_text || article.summary).split('WHY IT MATTERS:');
  const mainText = parts[0].trim();
  const whyItMatters = parts.length > 1 ? parts[1].trim() : null;

  return (
    <div className="newsletter-item">
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div className="item-source-badge">
          <span>{article.source}</span>
          <span style={{ opacity: 0.6 }}>•</span>
          <span>{article.sentiment}</span>
        </div>

        <div style={{ display: 'flex', gap: 12 }}>
          {article.impact_level === 'High' && (
            <span className="badge badge-bearish" style={{ background: '#be123c', color: '#fff' }}>
              <Zap size={10} fill="#fff" /> High Impact
            </span>
          )}
          <button
            onClick={() => onBookmark(article.id)}
            className="btn-icon"
            style={{ width: 32, height: 32 }}
            title="Bookmark this story"
          >
            <Bookmark size={15} fill={article.is_bookmarked ? '#6366f1' : 'none'} color={article.is_bookmarked ? '#6366f1' : 'var(--text-muted)'} />
          </button>
        </div>
      </div>

      <h3 className="item-title" onClick={() => onSelect(article)}>
        {article.title}
      </h3>

      <p className="item-body">
        {mainText}
      </p>

      {whyItMatters && (
        <div className="why-it-matters">
          <div className="why-title">
            <ShieldCheck size={16} /> Why It Matters
          </div>
          <div className="why-content">
            {whyItMatters}
          </div>
        </div>
      )}

      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginTop: 16 }}>
        <div className="entities-tags">
          {article.entity_list && article.entity_list.map((ent, idx) => (
            <span key={idx} className="entity-tag" style={{ fontSize: '0.8rem' }}>#{ent}</span>
          ))}
        </div>

        <a
          href={article.url}
          target="_blank"
          rel="noopener noreferrer"
          className="btn btn-secondary"
          style={{ fontSize: '0.8rem', padding: '6px 12px' }}
        >
          Read Source <ExternalLink size={12} />
        </a>
      </div>
    </div>
  );
};

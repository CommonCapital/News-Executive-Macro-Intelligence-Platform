import React from 'react';
import { X, ExternalLink, Bookmark, BarChart2, Eye, Calendar, Sparkles } from 'lucide-react';
import type { Article } from '../types';

interface ArticleModalProps {
  article: Article | null;
  onClose: () => void;
  onBookmark: (id: number) => void;
}

export const ArticleModal: React.FC<ArticleModalProps> = ({ article, onClose, onBookmark }) => {
  if (!article) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content glass-panel" onClick={(e) => e.stopPropagation()}>
        <button className="btn-icon modal-close" onClick={onClose}>
          <X size={18} />
        </button>

        <div style={{ display: 'flex', gap: 10, marginBottom: 20 }}>
          <span className={`badge badge-${article.category}`}>
            {article.category.toUpperCase()}
          </span>
          <span className={`badge badge-${article.sentiment.toLowerCase()}`}>
            Sentiment: {article.sentiment} ({article.sentiment_score})
          </span>
          <span className="badge badge-geopolitics">
            Impact: {article.impact_level}
          </span>
        </div>

        <h2 style={{ fontSize: '1.8rem', fontWeight: 700, lineHeight: 1.3, marginBottom: 16 }}>
          {article.title}
        </h2>

        <div style={{ display: 'flex', alignItems: 'center', gap: 16, color: 'var(--text-muted)', fontSize: '0.9rem', marginBottom: 28, paddingBottom: 16, borderBottom: '1px solid var(--border-color)' }}>
          <span>Source: <strong style={{ color: 'var(--text-main)' }}>{article.source}</strong></span>
          <span style={{ display: 'flex', alignItems: 'center', gap: 4 }}><Calendar size={14} /> {new Date(article.published_at).toLocaleString()}</span>
          <span style={{ display: 'flex', alignItems: 'center', gap: 4 }}><Eye size={14} /> {article.views} views</span>
        </div>

        <div style={{ background: 'var(--bg-secondary)', padding: 24, borderRadius: 14, border: '1px solid var(--border-color)', marginBottom: 28 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: '#818cf8', fontWeight: 600, marginBottom: 12 }}>
            <Sparkles size={18} />
            <span>AI Executive Briefing & Key Takeaways</span>
          </div>
          <p style={{ fontSize: '1.05rem', lineHeight: 1.7, color: 'var(--text-main)' }}>
            {article.full_text || article.summary}
          </p>
        </div>

        {article.entity_list && article.entity_list.length > 0 && (
          <div style={{ marginBottom: 32 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-muted)', marginBottom: 10 }}>
              <BarChart2 size={16} /> Impacted Global Entities / Assets
            </div>
            <div className="entities-tags">
              {article.entity_list.map((ent, idx) => (
                <span key={idx} className="entity-tag" style={{ fontSize: '0.9rem', padding: '6px 14px', background: 'rgba(99, 102, 241, 0.1)', color: '#818cf8', borderColor: 'var(--accent-indigo)' }}>
                  #{ent}
                </span>
              ))}
            </div>
          </div>
        )}

        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingTop: 24, borderTop: '1px solid var(--border-color)' }}>
          <button
            onClick={() => onBookmark(article.id)}
            className={`btn ${article.is_bookmarked ? 'btn-primary' : 'btn-secondary'}`}
          >
            <Bookmark size={18} fill={article.is_bookmarked ? '#fff' : 'none'} />
            {article.is_bookmarked ? 'Saved to Bookmarks' : 'Bookmark for Later'}
          </button>

          <a
            href={article.url}
            target="_blank"
            rel="noopener noreferrer"
            className="btn btn-primary"
            style={{ textDecoration: 'none' }}
          >
            Read Original Source <ExternalLink size={16} />
          </a>
        </div>
      </div>
    </div>
  );
};

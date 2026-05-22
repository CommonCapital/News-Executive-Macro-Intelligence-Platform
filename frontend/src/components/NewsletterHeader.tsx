import React from 'react';
import { Calendar, Clock, CheckCircle2 } from 'lucide-react';
import type { Article } from '../types';

interface NewsletterHeaderProps {
  articles: Article[];
}

export const NewsletterHeader: React.FC<NewsletterHeaderProps> = ({ articles }) => {
  const highImpact = articles.filter(a => a.impact_level === 'High').slice(0, 3);
  
  const today = new Date().toLocaleDateString('en-US', {
    weekday: 'long',
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  });

  return (
    <div className="newsletter-masthead">
      <div className="newsletter-subtitle">The Executive Global Macro Digest</div>
      <h1 className="newsletter-title">News Aggregator</h1>
      <div className="newsletter-meta">
        <span style={{ display: 'flex', alignItems: 'center', gap: 6 }}><Calendar size={15} /> {today}</span>
        <span>•</span>
        <span style={{ display: 'flex', alignItems: 'center', gap: 6 }}><Clock size={15} /> 5 min read</span>
      </div>

      {highImpact.length > 0 && (
        <div className="takeaways-box" style={{ marginTop: 36, textAlign: 'left' }}>
          <div className="takeaways-title">
            <CheckCircle2 size={18} /> Top Takeaways In 2 Minutes
          </div>
          <ul className="takeaways-list">
            {highImpact.map((art, idx) => (
              <li key={idx}>
                <span className="takeaway-bullet">•</span>
                <span><strong>{art.source}:</strong> {art.title}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};

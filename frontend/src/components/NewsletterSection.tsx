import React from 'react';
import { Globe, TrendingUp, DollarSign } from 'lucide-react';
import { NewsletterItem } from './NewsletterItem';
import type { Article } from '../types';

interface NewsletterSectionProps {
  title: string;
  category: 'geopolitics' | 'geoeconomics' | 'market';
  articles: Article[];
  onBookmark: (id: number) => void;
  onSelect: (article: Article) => void;
}

export const NewsletterSection: React.FC<NewsletterSectionProps> = ({
  title,
  category,
  articles,
  onBookmark,
  onSelect
}) => {
  const sectionArticles = articles.filter(art => art.category === category);

  if (sectionArticles.length === 0) return null;

  const getIcon = () => {
    switch (category) {
      case 'geopolitics': return <Globe size={24} color="var(--accent-navy)" />;
      case 'geoeconomics': return <TrendingUp size={24} color="var(--accent-navy)" />;
      case 'market': return <DollarSign size={24} color="var(--accent-navy)" />;
    }
  };

  return (
    <div className="newsletter-section">
      <div className="section-ribbon">
        {getIcon()}
        <h2>{title}</h2>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>
        {sectionArticles.map((art) => (
          <NewsletterItem
            key={art.id}
            article={art}
            onBookmark={onBookmark}
            onSelect={onSelect}
          />
        ))}
      </div>
    </div>
  );
};

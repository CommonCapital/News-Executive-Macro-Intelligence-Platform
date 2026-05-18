export interface Article {
  id: number;
  title: string;
  summary: string;
  full_text?: string;
  url: string;
  source: string;
  category: 'geopolitics' | 'geoeconomics' | 'market';
  published_at: string;
  sentiment: 'Bullish' | 'Bearish' | 'Neutral';
  sentiment_score: number;
  impact_level: 'High' | 'Medium' | 'Low';
  entities?: string;
  entity_list: string[];
  is_bookmarked: boolean;
  views: number;
}

export interface AnalyticsStats {
  total_articles: number;
  geopolitical_risk_index: number;
  market_mood: number;
  category_distribution: {
    geopolitics?: number;
    geoeconomics?: number;
    market?: number;
  };
  sentiment_distribution: {
    Bullish?: number;
    Bearish?: number;
    Neutral?: number;
  };
  top_entities: { entity: string; count: number }[];
}

export interface FilterState {
  category: 'All' | 'geopolitics' | 'geoeconomics' | 'market';
  search: string;
  sentiment: 'All' | 'Bullish' | 'Bearish' | 'Neutral';
  impact_level: 'All' | 'High' | 'Medium' | 'Low';
  is_bookmarked: boolean | null;
}

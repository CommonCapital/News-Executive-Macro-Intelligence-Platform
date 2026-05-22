import React, { useState, useEffect, useCallback } from 'react';
import { LayoutGrid, BookOpen } from 'lucide-react';
import { Navbar } from './components/Navbar';
import { LiveTicker } from './components/LiveTicker';
import { StatsOverview } from './components/StatsOverview';
import { CategoryTabs } from './components/CategoryTabs';
import { ArticleCard } from './components/ArticleCard';
import { ArticleModal } from './components/ArticleModal';
import { NewsletterHeader } from './components/NewsletterHeader';
import { NewsletterSection } from './components/NewsletterSection';
import type { Article, AnalyticsStats, FilterState } from './types';
import './App.css';

export const App: React.FC = () => {
  const [viewMode, setViewMode] = useState<'newsletter' | 'grid'>('newsletter');
  const [articles, setArticles] = useState<Article[]>([]);
  const [stats, setStats] = useState<AnalyticsStats | null>(null);
  const [selectedArticle, setSelectedArticle] = useState<Article | null>(null);
  const [isRefreshing, setIsRefreshing] = useState<boolean>(false);
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  const [filters, setFilters] = useState<FilterState>({
    category: 'All',
    search: '',
    sentiment: 'All',
    impact_level: 'All',
    is_bookmarked: null,
  });

  const fetchStats = async () => {
    try {
      const res = await fetch('/api/analytics/stats');
      if (res.ok) {
        const data = await res.json();
        setStats(data);
      }
    } catch (error) {
      console.error('Failed to fetch analytics stats:', error);
    }
  };

  const fetchArticles = useCallback(async () => {
    try {
      const params = new URLSearchParams();
      if (filters.category !== 'All') params.append('category', filters.category);
      if (filters.search) params.append('search', filters.search);
      if (filters.sentiment !== 'All') params.append('sentiment', filters.sentiment);
      if (filters.impact_level !== 'All') params.append('impact_level', filters.impact_level);
      if (filters.is_bookmarked !== null) params.append('is_bookmarked', 'true');
      params.append('limit', '50');

      const res = await fetch(`/api/news?${params.toString()}`);
      if (res.ok) {
        const data = await res.json();
        setArticles(data);
      }
    } catch (error) {
      console.error('Failed to fetch articles:', error);
    }
  }, [filters]);

  useEffect(() => {
    fetchStats();
  }, []);

  useEffect(() => {
    const timer = setTimeout(() => {
      fetchArticles();
    }, 250);
    return () => clearTimeout(timer);
  }, [fetchArticles]);

  useEffect(() => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/api/news/ws`;
    
    console.log('[WebSocket] Connecting to real-time stream:', wsUrl);
    let ws = new WebSocket(wsUrl);
    let reconnectTimeout: any;

    const connect = () => {
      ws.onopen = () => {
        console.log('[WebSocket] Persistent real-time connection established.');
      };

      ws.onmessage = (event) => {
        try {
          const newArticle = JSON.parse(event.data);
          console.log('[WebSocket] Received real-time breaking story:', newArticle);
          
          setArticles((prev) => {
            if (prev.some((art) => art.id === newArticle.id || art.url === newArticle.url)) {
              return prev;
            }
            return [newArticle, ...prev];
          });
          
          fetchStats();
          showToast(`⚡ BREAKING: [${newArticle.source}] ${newArticle.title}`);
        } catch (err) {
          console.error('[WebSocket] Failed to parse message payload:', err);
        }
      };

      ws.onerror = (err) => {
        console.error('[WebSocket] Error encountered:', err);
      };

      ws.onclose = () => {
        console.warn('[WebSocket] Connection closed. Attempting reconnect in 5s...');
        reconnectTimeout = setTimeout(() => {
          ws = new WebSocket(wsUrl);
          connect();
        }, 5000);
      };
    };

    connect();

    return () => {
      ws.close();
      clearTimeout(reconnectTimeout);
    };
  }, []);

  const handleUpdateFilter = (key: keyof FilterState, value: any) => {
    setFilters((prev) => ({ ...prev, [key]: value }));
  };

  const handleBookmark = async (id: number) => {
    try {
      const res = await fetch(`/api/news/${id}/bookmark`, { method: 'POST' });
      if (res.ok) {
        const { is_bookmarked } = await res.json();
        setArticles((prev) =>
          prev.map((art) => (art.id === id ? { ...art, is_bookmarked } : art))
        );
        if (selectedArticle && selectedArticle.id === id) {
          setSelectedArticle((prev) => prev ? { ...prev, is_bookmarked } : null);
        }
        showToast(is_bookmarked ? 'Article added to bookmarks' : 'Removed from bookmarks');
      }
    } catch (error) {
      console.error('Failed to toggle bookmark:', error);
    }
  };

  const handleSelectArticle = async (article: Article) => {
    setSelectedArticle(article);
    try {
      await fetch(`/api/news/${article.id}`);
      setArticles((prev) =>
        prev.map((art) => (art.id === article.id ? { ...art, views: art.views + 1 } : art))
      );
    } catch (e) {
      console.error('Failed to increment views', e);
    }
  };

  const handleRefreshRSS = async () => {
    setIsRefreshing(true);
    showToast('Scanning global news feeds...');
    try {
      const res = await fetch('/api/news/refresh', { method: 'POST' });
      if (res.ok) {
        const data = await res.json();
        await fetchArticles();
        await fetchStats();
        showToast(`Feed refresh complete. Ingested ${data.inserted_count} new items.`);
      }
    } catch (error) {
      console.error('Failed to refresh RSS:', error);
      showToast('Error refreshing news feeds.');
    } finally {
      setIsRefreshing(false);
    }
  };

  const showToast = (msg: string) => {
    setToastMessage(msg);
    setTimeout(() => {
      setToastMessage((prev) => (prev === msg ? null : prev));
    }, 4000);
  };

  return (
    <div className="app-container">
      <Navbar
        onRefresh={handleRefreshRSS}
        isRefreshing={isRefreshing}
        bookmarkedOnly={filters.is_bookmarked}
        setBookmarkedOnly={(val) => handleUpdateFilter('is_bookmarked', val)}
      />

      <LiveTicker articles={articles} onSelectArticle={handleSelectArticle} />

      <div style={{ display: 'flex', justifyContent: 'center' }}>
        <div className="view-toggle">
          <button
            onClick={() => setViewMode('newsletter')}
            className={`toggle-btn ${viewMode === 'newsletter' ? 'active' : ''}`}
          >
            <BookOpen size={16} /> Executive Newsletter Digest
          </button>
          <button
            onClick={() => setViewMode('grid')}
            className={`toggle-btn ${viewMode === 'grid' ? 'active' : ''}`}
          >
            <LayoutGrid size={16} /> Interactive Intelligence Grid
          </button>
        </div>
      </div>

      {viewMode === 'newsletter' ? (
        <div className="newsletter-container">
          <NewsletterHeader articles={articles} />
          
          <NewsletterSection
            title="I. Geopolitics & Global Security"
            category="geopolitics"
            articles={articles}
            onBookmark={handleBookmark}
            onSelect={handleSelectArticle}
          />

          <NewsletterSection
            title="II. Geoeconomics & Trade Corridors"
            category="geoeconomics"
            articles={articles}
            onBookmark={handleBookmark}
            onSelect={handleSelectArticle}
          />

          <NewsletterSection
            title="III. Global Markets & Capital Flows"
            category="market"
            articles={articles}
            onBookmark={handleBookmark}
            onSelect={handleSelectArticle}
          />
        </div>
      ) : (
        <>
          <StatsOverview stats={stats} />
          <CategoryTabs filters={filters} onUpdateFilter={handleUpdateFilter} />

          {articles.length === 0 ? (
            <div className="empty-state glass-panel">
              <h3>No intelligence items found matching your criteria</h3>
              <p>Try adjusting your search filters, category selection, or refresh the RSS feeds.</p>
              <button onClick={handleRefreshRSS} className="btn btn-primary">
                Scan All Feeds
              </button>
            </div>
          ) : (
            <div className="articles-grid">
              {articles.map((art) => (
                <ArticleCard
                  key={art.id}
                  article={art}
                  onBookmark={handleBookmark}
                  onSelect={handleSelectArticle}
                />
              ))}
            </div>
          )}
        </>
      )}

      <ArticleModal
        article={selectedArticle}
        onClose={() => setSelectedArticle(null)}
        onBookmark={handleBookmark}
      />

      {toastMessage && (
        <div className="toast">
          <span>{toastMessage}</span>
        </div>
      )}
    </div>
  );
};

export default App;

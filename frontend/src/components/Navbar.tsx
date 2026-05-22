import React from 'react';
import { Globe, RefreshCw, Bookmark } from 'lucide-react';

interface NavbarProps {
  onRefresh: () => void;
  isRefreshing: boolean;
  bookmarkedOnly: boolean | null;
  setBookmarkedOnly: (val: boolean | null) => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  onRefresh,
  isRefreshing,
  bookmarkedOnly,
  setBookmarkedOnly,
}) => {
  return (
    <nav className="navbar glass-panel">
      <div className="brand">
        <div className="brand-icon">
          <Globe size={22} />
        </div>
        <span>News Aggregator</span>
      </div>

      <div className="nav-controls">
        <button
          onClick={() => setBookmarkedOnly(bookmarkedOnly ? null : true)}
          className={`btn ${bookmarkedOnly ? 'btn-primary' : 'btn-secondary'}`}
          title="Toggle Bookmarked Articles"
        >
          <Bookmark size={18} fill={bookmarkedOnly ? '#fff' : 'none'} />
          {bookmarkedOnly ? 'Saved News' : 'Bookmarks'}
        </button>

        <button
          onClick={onRefresh}
          disabled={isRefreshing}
          className="btn btn-primary"
        >
          <RefreshCw size={18} className={isRefreshing ? 'animate-pulse' : ''} />
          {isRefreshing ? 'Scanning Feeds...' : 'Refresh RSS'}
        </button>
      </div>
    </nav>
  );
};

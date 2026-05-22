import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

import feedparser
import httpx
import asyncio
import logging
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from textblob import TextBlob
from app.models import Article
from typing import List, Dict, Any
from app.config import settings
import redis.asyncio as redis
import json

logger = logging.getLogger(__name__)

redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)

RSS_FEEDS = [
    {"url": "http://feeds.bbci.co.uk/news/world/rss.xml", "source": "BBC World", "default_cat": "geopolitics"},
    {"url": "https://www.aljazeera.com/xml/rss/all.xml", "source": "Al Jazeera", "default_cat": "geopolitics"},
    {"url": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114", "source": "CNBC Markets", "default_cat": "market"},
    {"url": "https://rss.nytimes.com/services/xml/rss/nyt/World.xml", "source": "New York Times", "default_cat": "geopolitics"},
    {"url": "https://rss.nytimes.com/services/xml/rss/nyt/Economy.xml", "source": "New York Times", "default_cat": "geoeconomics"},
    {"url": "https://feeds.a.dj.com/rss/RSSWorldNews.xml", "source": "Wall Street Journal", "default_cat": "geopolitics"},
    {"url": "https://feeds.a.dj.com/rss/WSJcomUSBusiness.xml", "source": "Wall Street Journal", "default_cat": "market"},
    {"url": "https://techcrunch.com/feed/", "source": "TechCrunch", "default_cat": "market"},
    {"url": "https://www.economist.com/finance-and-economics/rss.xml", "source": "The Economist", "default_cat": "geoeconomics"}
]

CURATED_ENTITIES = [
    "USA", "China", "Federal Reserve", "EU", "Russia", "OPEC", "Semiconductors", 
    "Gold", "Oil", "NATO", "Treasury", "AI", "Taiwan", "Tariffs", "ECB", "BOJ", 
    "Inflation", "Supply Chain", "LNG", "BRICS", "Middle East", "Apple", "Nvidia", "Microsoft"
]

HIGH_IMPACT_KEYWORDS = [
    "war", "crisis", "rate", "fed", "tariff", "sanction", "crash", "surge", 
    "record", "escalation", "emergency", "breakthrough", "collapse", "embargo", "geopolitical"
]

SYNTHETIC_NEWS = [
    {
        "title": "Bloomberg: Global Sovereign Wealth Funds Pivot $400B to AI Infrastructure",
        "summary": "In a seismic capital reallocation, Middle Eastern and Asian sovereign funds have deployed over $400 billion into hyperscale data centers, custom silicon fabs, and dedicated nuclear power generation projects across the globe.",
        "full_text": "LONDON (Bloomberg) — Top sovereign wealth asset managers have formally recalibrated their 10-year target portfolios. Moving away from traditional commercial real estate and sovereign debt, funds are locking up multi-decade power purchase agreements and securing raw semiconductor supply lines.\n\nWHY IT MATTERS: This massive influx of sovereign capital insulates the AI boom from public equity market volatility, creating an unassailable geopolitical moat for nations hosting next-generation compute infrastructure.",
        "url": "https://simnews.org/markets/bloomberg-swf-ai-400b-2026",
        "source": "Bloomberg",
        "category": "market",
        "entities": "AI, Middle East, Semiconductors"
    },
    {
        "title": "Wall Street Journal: Treasury Yield Curve Normalizes as Markets Price in Decoupling Premium",
        "summary": "The 2-year / 10-year US Treasury yield curve un-inverted for the first time in 34 months following shifting expectations regarding long-term structural supply chain reshoring costs.",
        "full_text": "NEW YORK (WSJ) — Fixed income markets reached an inflection point on Tuesday. The historic normalization of benchmark debt yields reflects a growing consensus among institutional bond traders that sustained geoeconomic friction and tariff regimes will establish a higher floor for terminal inflation.\n\nWHY IT MATTERS: Corporations seeking capital for industrial reshoring projects will face permanently higher borrowing costs, fundamentally altering hurdle rates for global manufacturing conglomerates.",
        "url": "https://simnews.org/markets/wsj-yield-curve-normalizes-2026",
        "source": "Wall Street Journal",
        "category": "market",
        "entities": "USA, Treasury, Inflation, Federal Reserve"
    },
    {
        "title": "The Economist: The Great Maritime Re-Routing and the Fragmentation of Global Core Trade",
        "summary": "As choke points in the Red Sea and South China Sea experience persistent militarization, global maritime conglomerates are forging expensive, permanent alternative trade corridors around Southern Africa and South America.",
        "full_text": "LONDON (The Economist) — For five decades, the globalization paradigm relied upon flawless, low-cost container transit through narrow international straits. That era has definitively ended. New insurance actuarial tables reflect permanent geopolitical premiums across maritime arteries.\n\nWHY IT MATTERS: The systemic lengthening of nautical trade routes acts as a permanent geoeconomic tax on global consumers, eroding profit margins for intermediate goods producers and accelerating near-shoring efforts in Mexico and Eastern Europe.",
        "url": "https://simnews.org/geoecon/economist-maritime-rerouting-2026",
        "source": "The Economist",
        "category": "geoeconomics",
        "entities": "Supply Chain, Inflation, Middle East, EU"
    },
    {
        "title": "New York Times: Trilateral Indo-Pacific Security Dialogue Establishes Critical Tech Defense Umbrella",
        "summary": "Defense ministers from the US, Japan, and Australia signed a historic pact in Honolulu to unify satellite reconnaissance networks and establish joint cybersecurity command structures protecting undersea fiber cables.",
        "full_text": "HONOLULU (NYT) — In response to escalating gray-zone maritime incursions, three major Pacific powers have codified a comprehensive mutual technological defense framework. The treaty establishes automated intelligence-sharing pipelines and allocates sovereign defense budgets toward hardening subsea data infrastructure.\n\nWHY IT MATTERS: Undersea fiber cables carry 98% of trans-oceanic digital financial transactions. This accord signals that Western powers now view digital connectivity conduits as sovereign territory subject to collective defense protocols.",
        "url": "https://simnews.org/geopol/nyt-pacific-tech-defense-2026",
        "source": "New York Times",
        "category": "geopolitics",
        "entities": "USA, NATO, AI, Supply Chain"
    },
    {
        "title": "TechCrunch: Quantum Cryptography Silicon Breakthrough Achieved by European Deep-Tech Consortium",
        "summary": "Researchers in Leuven have successfully fabricated room-temperature quantum-resistant encryption chips using standard CMOS manufacturing lines, opening the door for immediate commercial deployment.",
        "full_text": "LEUVEN (TechCrunch) — The looming threat of 'Harvest Now, Decrypt Later' quantum attacks may have met its match. A pan-European academic and commercial venture announced the mass fabrication of specialized cryptographic coprocessors compatible with current server architectures.\n\nWHY IT MATTERS: This breakthrough neutralizes one of the most destabilizing cyber threats in modern geopolitics, securing international banking ledgers and sovereign communication networks against quantum decryption.",
        "url": "https://simnews.org/markets/techcrunch-quantum-crypto-silicon-2026",
        "source": "TechCrunch",
        "category": "market",
        "entities": "EU, AI, Semiconductors"
    },
    {
        "title": "US and EU Agree on Joint Semiconductor Supply Chain Strategic Reserve",
        "summary": "In a landmark geoeconomic pact, top trade officials from Washington and Brussels finalized an agreement to pool critical raw materials and wafer reserves, aiming to insulate Western tech industries from geopolitical chokepoints in the Indo-Pacific.",
        "full_text": "WASHINGTON — Negotiators from the United States and the European Union have formally announced the creation of the Transatlantic Semiconductor Shield (TSS). The initiative commits both blocs to maintaining a minimum 90-day buffer of strategic rare earth elements, specialized gases, and advanced packaging materials.\n\nWHY IT MATTERS: This bilateral geoeconomic realignment directly targets vulnerabilities exposed during recent tensions across maritime trade routes.",
        "url": "https://simnews.org/geoecon/us-eu-semi-pact-2026",
        "source": "Global Macro Wire",
        "category": "geoeconomics",
        "entities": "USA, EU, Semiconductors, Supply Chain"
    },
    {
        "title": "Global Maritime Insurance Premiums Spike 45% Amid Chokepoint Rerouting",
        "summary": "Insurers have drastically hiked risk premiums for commercial vessels navigating major straits. Shipping conglomerates warn that sustained rerouting around Southern Africa could add up to 1.2% to global core consumer goods inflation by Q4.",
        "full_text": "LONDON — Freight forwarders and maritime underwriters reported unprecedented rate volatility this morning. The Baltic Dry Index surged following announcements by three major container lines that they would indefinitely suspend transit through high-risk corridors.\n\nWHY IT MATTERS: Geoeconomic models suggest the cost of shipping intermediate industrial goods between East Asia and Western Europe has reached multi-year highs.",
        "url": "https://simnews.org/geopol/maritime-premiums-spike-2026",
        "source": "Maritime Risk Intel",
        "category": "geopolitics",
        "entities": "Middle East, Supply Chain, Inflation"
    },
    {
        "title": "Federal Reserve Signals Prolonged Restrictive Policy as Inflation Pressures Re-emerge",
        "summary": "FOMC minutes reveal deep caution among central bankers regarding sticky service sector price growth. Treasury yields climbed sharply across the curve, sending equities into a broad sell-off during afternoon trading.",
        "full_text": "NEW YORK — Wall Street digested hawkish commentary from the central bank today. While headline inflation metrics have stabilized, underlying shelter and transportation components showed unexpected upward momentum.\n\nWHY IT MATTERS: Market participants have rapidly repriced expectations, pushing out the timeline for benchmark rate normalization into late 2027.",
        "url": "https://simnews.org/markets/fed-minutes-sticky-inflation-2026",
        "source": "Bloomberg Live",
        "category": "market",
        "entities": "Federal Reserve, Treasury, Inflation, USA"
    },
    {
        "title": "BRICS Financial Summit Concludes with Pilot Rollout of Cross-Border Digital Settlement Platform",
        "summary": "Finance ministers representing emerging market economies unveiled a decentralized settlement system backed by a commodity basket. The mechanism aims to reduce bilateral reliance on traditional dollar clearing networks.",
        "full_text": "SHANGHAI — The annual economic summit concluded with a technical demonstration of 'BridgePay', a cross-border wholesale CBDC bridge. The architecture enables participating central banks to clear trade imbalances in local currencies.\n\nWHY IT MATTERS: This decentralized clearing network is anchored by benchmark valuation indices for gold, crude oil, and grain exports, creating a structural alternative to SWIFT.",
        "url": "https://simnews.org/geoecon/brics-payment-pilot-2026",
        "source": "Eurasia Economic Review",
        "category": "geoeconomics",
        "entities": "BRICS, Gold, Oil, China, Russia"
    },
    {
        "title": "Crude Benchmark Brent Surges Past $88 Amid Strategic Reserve Replenishment Bids",
        "summary": "Global energy markets experienced aggressive bidding after sovereign buyers entered spot contracts to replenish depleted national reserves. Crude futures backwardation steepened significantly.",
        "full_text": "SINGAPORE — Energy traders reported robust physical demand from Asian refiners competing with government procurement agencies. The sudden tightening in near-term delivery schedules reflects heightened geopolitical anxiety regarding upstream production stability.\n\nWHY IT MATTERS: Sustained elevated crude prices threaten central bank inflation targets globally, forcing a delicate balancing act between monetary restraint and industrial competitiveness.",
        "url": "https://simnews.org/markets/brent-crude-surge-88-2026",
        "source": "Reuters Commodities",
        "category": "market",
        "entities": "Oil, OPEC"
    },
    {
        "title": "Taiwan Semiconductor Output Hits Record High Despite Heightened Regional Exercises",
        "summary": "Leading foundries posted blowout quarterly revenues driven by insatiable AI chip demand. Executive leadership reiterated robust contingency plans ensuring uninterrupted wafer fabrication.",
        "full_text": "TAIPEI — The island's primary chipmaking hubs demonstrated remarkable operational resilience. Advanced 2nm pilot lines are running ahead of schedule, with order books fully committed through the end of next year by top US hyperscalers.\n\nWHY IT MATTERS: The concentration of sub-3nm node manufacturing in regional foundries underscores the absolute criticality of cross-strait stability to the global technological economy.",
        "url": "https://simnews.org/markets/taiwan-semi-record-output-2026",
        "source": "Tech Trader Daily",
        "category": "market",
        "entities": "Taiwan, Semiconductors, AI"
    },
    {
        "title": "Critical Minerals Accord Signed Between Australia, Japan, and South Korea",
        "summary": "A trilateral geoeconomic framework establishes joint funding mechanisms for lithium, nickel, and rare earth extraction projects across the Southern Hemisphere.",
        "full_text": "TOKYO — In an effort to secure next-generation battery supply chains, top ministers signed a $5 billion co-investment pact. The treaty provides sovereign loan guarantees to mining ventures that commit to onshore refining within partner territories.\n\nWHY IT MATTERS: This strategic accord directly challenges dominant rare earth refining monopolies in East Asia, accelerating the bifurcation of global green energy supply lines.",
        "url": "https://simnews.org/geoecon/trilateral-minerals-accord-2026",
        "source": "Indo-Pacific Sentinel",
        "category": "geoeconomics",
        "entities": "Supply Chain, LNG"
    },
    {
        "title": "Gold Prices Hit New Nominal Highs as Central Banks Accelerate Reserve Diversification",
        "summary": "Bullion extended its parabolic rally as sovereign accumulation outpaced institutional ETF liquidations. Analysts cite structural shifts in global monetary reserve management.",
        "full_text": "ZURICH — Physical gold bars commanded premium spot rates across European trading desks. Sovereign entities in Asia and the Middle East continue to systematically increase the precious metal's weighting in their foreign exchange reserves.\n\nWHY IT MATTERS: The decoupling of gold prices from real US Treasury yields signals a profound, long-term shift in sovereign perception regarding fiat reserve currencies.",
        "url": "https://simnews.org/markets/gold-all-time-highs-2026",
        "source": "Financial Times",
        "category": "market",
        "entities": "Gold, Central Banks"
    },
    {
        "title": "EU Imposes Strict Tariffs on Subsidized Electric Vehicle Imports",
        "summary": "The European Commission finalized countervailing duties ranging from 17% to 38% on foreign EV imports, triggering warnings of retaliatory measures on agricultural exports.",
        "full_text": "BRUSSELS — Following an exhaustive 9-month investigation into state subsidies, trade regulators enacted defensive tariffs. The move highlights the escalating geoeconomic friction between decarbonization goals and domestic manufacturing protection.\n\nWHY IT MATTERS: The trade defensive posture marks the end of Europe's laissez-faire industrial policy, prioritizing domestic automotive employment over rapid consumer EV adoption.",
        "url": "https://simnews.org/geoecon/eu-ev-tariffs-enacted-2026",
        "source": "EuroNews Business",
        "category": "geoeconomics",
        "entities": "EU, Tariffs, China"
    },
    {
        "title": "Diplomatic Summit in Geneva Yields De-escalation Protocol for Cyber Infrastructure",
        "summary": "Representatives from 40 nations signed a binding convention prohibiting state-sponsored disruptions of civilian power grids and hospital communication networks.",
        "full_text": "GENEVA — Breakthrough consensus was achieved after marathon closed-door sessions. The treaty establishes international verification bodies and direct hotline communications to mitigate accidental cyber escalation during regional disputes.\n\nWHY IT MATTERS: The protocol establishes clear international norms and red lines in cyberspace, providing a foundation for bilateral de-escalation between rival superpowers.",
        "url": "https://simnews.org/geopol/geneva-cyber-protocol-2026",
        "source": "BBC World",
        "category": "geopolitics",
        "entities": "NATO, EU, USA"
    }
]

def analyze_text(title: str, summary: str) -> Dict[str, Any]:
    combined_text = f"{title} {summary}"
    blob = TextBlob(combined_text)
    polarity = blob.sentiment.polarity

    if polarity > 0.12:
        sentiment = "Bullish"
    elif polarity < -0.12:
        sentiment = "Bearish"
    else:
        sentiment = "Neutral"

    combined_lower = combined_text.lower()
    impact_level = "Medium"
    for kw in HIGH_IMPACT_KEYWORDS:
        if kw in combined_lower:
            impact_level = "High"
            break

    found_entities = []
    for ent in CURATED_ENTITIES:
        if ent.lower() in combined_lower:
            found_entities.append(ent)
    
    entities_str = ", ".join(found_entities) if found_entities else "Global"

    return {
        "sentiment": sentiment,
        "sentiment_score": round(polarity, 3),
        "impact_level": impact_level,
        "entities": entities_str
    }

async def fetch_rss_feeds() -> List[Dict[str, Any]]:
    articles = []
    async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
        for feed in RSS_FEEDS:
            try:
                response = await client.get(feed["url"])
                if response.status_code == 200:
                    parsed = feedparser.parse(response.text)
                    for entry in parsed.entries[:5]:  # top 5 per feed
                        title = entry.get("title", "").strip()
                        summary = entry.get("description", "").strip()
                        url = entry.get("link", "").strip()

                        if not title or not url:
                            continue

                        import re
                        summary_clean = re.sub(r'<[^>]+>', '', summary)

                        analysis = analyze_text(title, summary_clean)
                        
                        title_lower = title.lower()
                        cat = feed["default_cat"]
                        if "geopol" in title_lower or "war" in title_lower or "treaty" in title_lower or "military" in title_lower or "defense" in title_lower:
                            cat = "geopolitics"
                        elif "tariff" in title_lower or "trade" in title_lower or "sanction" in title_lower or "supply chain" in title_lower or "economy" in title_lower:
                            cat = "geoeconomics"
                        elif "market" in title_lower or "stock" in title_lower or "oil" in title_lower or "gold" in title_lower or "fed" in title_lower or "tech" in title_lower:
                            cat = "market"

                        articles.append({
                            "title": title,
                            "summary": summary_clean[:400] + ("..." if len(summary_clean) > 400 else ""),
                            "full_text": summary_clean + "\n\nWHY IT MATTERS: Real-time intelligence monitoring indicates potential volatility in exposed asset classes and regional trade corridors.",
                            "url": url,
                            "source": feed["source"],
                            "category": cat,
                            "published_at": datetime.now(timezone.utc),
                            "sentiment": analysis["sentiment"],
                            "sentiment_score": analysis["sentiment_score"],
                            "impact_level": analysis["impact_level"],
                            "entities": analysis["entities"],
                            "is_bookmarked": False,
                            "views": 0
                        })
            except Exception as e:
                logger.warning(f"Error fetching RSS feed {feed['url']}: {e}")
    return articles

async def scrape_and_store_articles(db: AsyncSession) -> int:
    logger.info("Executing live RSS feed sweep...")
    try:
        rss_articles = await fetch_rss_feeds()
    except Exception as e:
        logger.error(f"Error fetching RSS feeds: {e}")
        return 0
        
    inserted_count = 0
    inserted_articles = []
    for item in rss_articles:
        res = await db.execute(select(Article).where(Article.url == item["url"]))
        if not res.scalars().first():
            art = Article(**item)
            db.add(art)
            inserted_articles.append(art)
            inserted_count += 1

    if inserted_count > 0:
        await db.commit()
        logger.info(f"Successfully stored {inserted_count} new articles.")
        
        # Publish to Redis Pub/Sub in reverse order (oldest first so newest appears on top)
        for art in reversed(inserted_articles):
            entity_list = [e.strip() for e in art.entities.split(",")] if art.entities and art.entities != "Global" else []
            article_dict = {
                "id": art.id,
                "title": art.title,
                "summary": art.summary,
                "full_text": art.full_text,
                "url": art.url,
                "source": art.source,
                "category": art.category,
                "published_at": art.published_at.isoformat() if art.published_at else None,
                "sentiment": art.sentiment,
                "sentiment_score": art.sentiment_score,
                "impact_level": art.impact_level,
                "entities": art.entities,
                "is_bookmarked": art.is_bookmarked,
                "views": art.views,
                "entity_list": entity_list
            }
            try:
                await redis_client.publish("news:updates", json.dumps(article_dict))
                logger.info(f"Published real-time article to Redis news:updates: {art.title[:40]}...")
            except Exception as re:
                logger.warning(f"Failed to publish to Redis: {re}")
    else:
        logger.info("No new articles to store.")
        
    return inserted_count

async def seed_initial_articles(db: AsyncSession):
    # Purge synthetic dummy articles from the database to ensure the platform is "fully real"
    logger.info("Purging any existing synthetic dummy articles from the database...")
    from sqlalchemy import delete
    result = await db.execute(delete(Article).where(Article.url.like("https://simnews.org%")))
    await db.commit()
    deleted_count = result.rowcount
    if deleted_count > 0:
        logger.info(f"Purged {deleted_count} synthetic articles from database.")

    # Check if we have any articles left (which should be real RSS ones)
    res = await db.execute(select(Article).limit(1))
    existing = res.scalars().first()

    if not existing:
        logger.info("Database empty of real articles. Seeding initial RSS feed articles...")
        inserted = await scrape_and_store_articles(db)
        logger.info(f"Initial seeding completed. Ingested {inserted} real RSS articles.")
    else:
        logger.info("Database already contains real articles.")


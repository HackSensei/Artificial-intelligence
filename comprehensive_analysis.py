#!/usr/bin/env python3
"""
PrimeTrade AI Data Science Assignment Analysis
Comprehensive analysis of trader performance vs market sentiment
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Set style for better visualizations
plt.style.use('default')
sns.set_palette("husl")

def load_and_clean_data():
    """Load and clean both datasets"""
    print("=== LOADING AND CLEANING DATA ===")
    
    # Load datasets
    fear_greed_df = pd.read_csv('fear_greed_index.csv')
    historical_df = pd.read_csv('historical_data.csv')
    
    # Clean Fear & Greed data
    fear_greed_df['timestamp'] = pd.to_datetime(fear_greed_df['timestamp'], unit='s')
    fear_greed_df['date'] = pd.to_datetime(fear_greed_df['date'])
    
    # Clean Historical data
    historical_df['Timestamp IST'] = pd.to_datetime(historical_df['Timestamp IST'], format='%d-%m-%Y %H:%M')
    historical_df['Timestamp'] = pd.to_datetime(historical_df['Timestamp'], unit='ms')
    
    # Basic stats
    print(f"Fear & Greed Data: {fear_greed_df.shape[0]} rows, {fear_greed_df.shape[1]} columns")
    print(f"Historical Data: {historical_df.shape[0]} rows, {historical_df.shape[1]} columns")
    print(f"Date range Fear & Greed: {fear_greed_df.date.min()} to {fear_greed_df.date.max()}")
    print(f"Date range Historical: {historical_df['Timestamp IST'].min()} to {historical_df['Timestamp IST'].max()}")
    
    return fear_greed_df, historical_df

def exploratory_analysis(fear_greed_df, historical_df):
    """Perform exploratory data analysis"""
    print("\n=== EXPLORATORY DATA ANALYSIS ===")
    
    # Fear & Greed analysis
    print("\nFear & Greed Index Statistics:")
    print(f"Mean value: {fear_greed_df['value'].mean():.2f}")
    print(f"Std deviation: {fear_greed_df['value'].std():.2f}")
    print(f"Min/Max: {fear_greed_df['value'].min()} / {fear_greed_df['value'].max()}")
    
    print("\nClassification Distribution:")
    print(fear_greed_df['classification'].value_counts())
    
    # Historical data analysis
    print("\nHistorical Trading Statistics:")
    print(f"Total volume (USD): ${historical_df['Size USD'].sum():,.0f}")
    print(f"Total PnL: ${historical_df['Closed PnL'].sum():,.0f}")
    print(f"Unique traders: {historical_df['Account'].nunique():,}")
    print(f"Unique coins: {historical_df['Coin'].nunique():,}")
    print(f"Total trades: {len(historical_df):,}")
    
    print("\nTrade Direction Distribution:")
    print(historical_df['Side'].value_counts())
    
    # Top coins
    print("\nTop 10 Coins by Volume:")
    top_coins = historical_df.groupby('Coin')['Size USD'].sum().sort_values(ascending=False).head(10)
    for coin, volume in top_coins.items():
        print(f"{coin}: ${volume:,.0f}")

def merge_datasets(fear_greed_df, historical_df):
    """Merge datasets for combined analysis"""
    print("\n=== MERGING DATASETS ===")
    
    # Create daily aggregated trading data
    daily_trading = historical_df.groupby(historical_df['Timestamp IST'].dt.date).agg({
        'Size USD': 'sum',
        'Closed PnL': 'sum',
        'Account': 'nunique',
        'Trade ID': 'count'
    }).reset_index()
    daily_trading.columns = ['date', 'total_volume_usd', 'total_pnl', 'unique_traders', 'trade_count']
    daily_trading['date'] = pd.to_datetime(daily_trading['date'])
    
    # Merge with fear & greed data
    merged_df = pd.merge(daily_trading, fear_greed_df, on='date', how='inner')
    
    print(f"Merged dataset shape: {merged_df.shape}")
    print(f"Date range: {merged_df.date.min()} to {merged_df.date.max()}")
    
    return merged_df

def correlation_analysis(merged_df):
    """Analyze correlations between trading metrics and market sentiment"""
    print("\n=== CORRELATION ANALYSIS ===")
    
    correlation_cols = ['total_volume_usd', 'total_pnl', 'unique_traders', 'trade_count', 'value']
    correlation_matrix = merged_df[correlation_cols].corr()
    
    print("Correlation Matrix:")
    print(correlation_matrix.round(3))
    
    print("\nKey Correlations with Fear & Greed Index:")
    correlations_with_sentiment = correlation_matrix['value'].sort_values(ascending=False)
    for metric, corr in correlations_with_sentiment.items():
        if metric != 'value':
            strength = "Strong" if abs(corr) > 0.5 else "Moderate" if abs(corr) > 0.3 else "Weak"
            direction = "Positive" if corr > 0 else "Negative"
            print(f"{metric}: {corr:.3f} ({strength} {direction})")
    
    return correlation_matrix

def sentiment_performance_analysis(merged_df):
    """Analyze trading performance by market sentiment classification"""
    print("\n=== SENTIMENT PERFORMANCE ANALYSIS ===")
    
    # Group by classification
    sentiment_performance = merged_df.groupby('classification').agg({
        'total_volume_usd': ['mean', 'sum', 'std'],
        'total_pnl': ['mean', 'sum', 'std'],
        'unique_traders': 'mean',
        'trade_count': ['mean', 'sum'],
        'value': 'mean'
    }).round(2)
    
    print("Trading Performance by Market Sentiment:")
    print(sentiment_performance)
    
    # Find best and worst performing sentiments
    avg_pnl_by_sentiment = merged_df.groupby('classification')['total_pnl'].mean()
    best_sentiment = avg_pnl_by_sentiment.idxmax()
    worst_sentiment = avg_pnl_by_sentiment.idxmin()
    
    print(f"\nBest performing sentiment: {best_sentiment} (Avg PnL: ${avg_pnl_by_sentiment[best_sentiment]:,.0f})")
    print(f"Worst performing sentiment: {worst_sentiment} (Avg PnL: ${avg_pnl_by_sentiment[worst_sentiment]:,.0f})")
    
    return sentiment_performance

def trader_analysis(historical_df):
    """Analyze individual trader performance"""
    print("\n=== TRADER PERFORMANCE ANALYSIS ===")
    
    # Calculate trader metrics
    trader_performance = historical_df.groupby('Account').agg({
        'Size USD': 'sum',
        'Closed PnL': 'sum',
        'Trade ID': 'count',
        'Timestamp IST': ['min', 'max']
    }).reset_index()
    
    # Flatten column names
    trader_performance.columns = ['account', 'total_volume', 'total_pnl', 'trade_count', 'first_trade', 'last_trade']
    
    # Calculate additional metrics
    trader_performance['avg_trade_size'] = trader_performance['total_volume'] / trader_performance['trade_count']
    
    # Calculate win rate
    win_rates = historical_df.groupby('Account')['Closed PnL'].apply(
        lambda x: (x > 0).sum() / len(x) if len(x) > 0 else 0
    )
    trader_performance['win_rate'] = win_rates.values
    
    # Overall statistics
    print(f"Total traders: {len(trader_performance):,}")
    print(f"Profitable traders: {(trader_performance['total_pnl'] > 0).sum():,} ({(trader_performance['total_pnl'] > 0).mean()*100:.1f}%)")
    print(f"Average trader PnL: ${trader_performance['total_pnl'].mean():,.0f}")
    print(f"Average win rate: {trader_performance['win_rate'].mean()*100:.1f}%")
    
    # Top performers
    print("\nTop 10 Traders by PnL:")
    top_traders = trader_performance.sort_values('total_pnl', ascending=False).head(10)
    for _, trader in top_traders.iterrows():
        print(f"Account: {trader['account'][:10]}... | PnL: ${trader['total_pnl']:,.0f} | Trades: {trader['trade_count']} | Win Rate: {trader['win_rate']*100:.1f}%")
    
    return trader_performance

def generate_insights(merged_df, correlation_matrix, sentiment_performance, trader_performance):
    """Generate key insights and trading recommendations"""
    print("\n=== KEY INSIGHTS AND RECOMMENDATIONS ===")
    
    insights = []
    
    # Market sentiment insights
    avg_sentiment = merged_df['value'].mean()
    most_common_sentiment = merged_df['classification'].mode()[0]
    
    insights.append(f"• Average market sentiment index: {avg_sentiment:.1f} ({most_common_sentiment})")
    insights.append(f"• Total trading volume analyzed: ${merged_df['total_volume_usd'].sum():,.0f}")
    insights.append(f"• Total PnL analyzed: ${merged_df['total_pnl'].sum():,.0f}")
    
    # Correlation insights
    volume_corr = correlation_matrix.loc['value', 'total_volume_usd']
    pnl_corr = correlation_matrix.loc['value', 'total_pnl']
    
    if abs(volume_corr) > 0.3:
        insights.append(f"• Strong correlation ({volume_corr:.3f}) between market sentiment and trading volume")
    elif abs(volume_corr) > 0.1:
        insights.append(f"• Moderate correlation ({volume_corr:.3f}) between market sentiment and trading volume")
    else:
        insights.append(f"• Weak correlation ({volume_corr:.3f}) between market sentiment and trading volume")
    
    # Performance insights
    best_sentiment = merged_df.groupby('classification')['total_pnl'].mean().idxmax()
    worst_sentiment = merged_df.groupby('classification')['total_pnl'].mean().idxmin()
    
    insights.append(f"• Best trading conditions: {best_sentiment}")
    insights.append(f"• Worst trading conditions: {worst_sentiment}")
    
    # Trader insights
    profitable_traders = (trader_performance['total_pnl'] > 0).sum()
    total_traders = len(trader_performance)
    insights.append(f"• {profitable_traders}/{total_traders} traders ({profitable_traders/total_traders*100:.1f}%) are profitable")
    
    # Risk insights
    volatility_by_sentiment = merged_df.groupby('classification')['total_pnl'].std()
    most_volatile = volatility_by_sentiment.idxmax()
    least_volatile = volatility_by_sentiment.idxmin()
    
    insights.append(f"• Most volatile sentiment: {most_volatile}")
    insights.append(f"• Least volatile sentiment: {least_volatile}")
    
    print("\nKEY FINDINGS:")
    for insight in insights:
        print(insight)
    
    # Trading recommendations
    print("\nTRADING STRATEGY RECOMMENDATIONS:")
    
    recommendations = []
    
    # Volume-based recommendations
    if volume_corr > 0.3:
        recommendations.append("1. Increase position sizes during high sentiment (greed) periods due to higher volume")
    elif volume_corr < -0.3:
        recommendations.append("1. Consider contrarian strategy - increase activity during fear periods")
    
    # PnL-based recommendations
    if pnl_corr > 0.3:
        recommendations.append("2. Align trading strategy with market sentiment - be more bullish during greed periods")
    elif pnl_corr < -0.3:
        recommendations.append("2. Consider contrarian approach - be more cautious during extreme greed")
    
    # Risk management recommendations
    recommendations.append("3. Implement stricter risk controls during " + most_volatile + " periods")
    recommendations.append("4. Focus on trading during " + best_sentiment + " for higher success rates")
    
    # Portfolio recommendations
    recommendations.append("5. Diversify trading approaches across different sentiment regimes")
    
    for rec in recommendations:
        print(rec)
    
    return insights, recommendations

def create_visualizations(merged_df, fear_greed_df, historical_df):
    """Create key visualizations"""
    print("\n=== CREATING VISUALIZATIONS ===")
    
    # Create figure with subplots
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    fig.suptitle('PrimeTrade AI: Market Sentiment vs Trading Performance Analysis', fontsize=16, fontweight='bold')
    
    # 1. Fear & Greed Index Over Time
    axes[0,0].plot(fear_greed_df['date'], fear_greed_df['value'], linewidth=2)
    axes[0,0].set_title('Fear & Greed Index Over Time')
    axes[0,0].set_xlabel('Date')
    axes[0,0].set_ylabel('Index Value')
    axes[0,0].tick_params(axis='x', rotation=45)
    axes[0,0].grid(True, alpha=0.3)
    
    # 2. Trading Volume vs Sentiment
    axes[0,1].scatter(merged_df['value'], merged_df['total_volume_usd'], alpha=0.6)
    axes[0,1].set_title('Trading Volume vs Market Sentiment')
    axes[0,1].set_xlabel('Fear & Greed Index')
    axes[0,1].set_ylabel('Daily Volume (USD)')
    axes[0,1].grid(True, alpha=0.3)
    
    # 3. PnL vs Sentiment
    axes[0,2].scatter(merged_df['value'], merged_df['total_pnl'], alpha=0.6, color='green')
    axes[0,2].set_title('Daily PnL vs Market Sentiment')
    axes[0,2].set_xlabel('Fear & Greed Index')
    axes[0,2].set_ylabel('Daily PnL (USD)')
    axes[0,2].grid(True, alpha=0.3)
    
    # 4. Performance by Sentiment Classification
    sentiment_pnl = merged_df.groupby('classification')['total_pnl'].mean().sort_values()
    axes[1,0].barh(sentiment_pnl.index, sentiment_pnl.values)
    axes[1,0].set_title('Average Daily PnL by Sentiment')
    axes[1,0].set_xlabel('Average PnL (USD)')
    
    # 5. Volume by Sentiment Classification
    sentiment_volume = merged_df.groupby('classification')['total_volume_usd'].mean().sort_values()
    axes[1,1].barh(sentiment_volume.index, sentiment_volume.values, color='orange')
    axes[1,1].set_title('Average Daily Volume by Sentiment')
    axes[1,1].set_xlabel('Average Volume (USD)')
    
    # 6. Sentiment Distribution
    sentiment_counts = merged_df['classification'].value_counts()
    axes[1,2].pie(sentiment_counts.values, labels=sentiment_counts.index, autopct='%1.1f%%')
    axes[1,2].set_title('Distribution of Trading Days by Sentiment')
    
    plt.tight_layout()
    plt.savefig('trading_sentiment_analysis.png', dpi=300, bbox_inches='tight')
    print("Visualization saved as 'trading_sentiment_analysis.png'")
    
    return fig

def main():
    """Main analysis function"""
    print("PRIMETRADE AI DATA SCIENCE ASSIGNMENT")
    print("=" * 50)
    
    # Load and clean data
    fear_greed_df, historical_df = load_and_clean_data()
    
    # Exploratory analysis
    exploratory_analysis(fear_greed_df, historical_df)
    
    # Merge datasets
    merged_df = merge_datasets(fear_greed_df, historical_df)
    
    # Correlation analysis
    correlation_matrix = correlation_analysis(merged_df)
    
    # Sentiment performance analysis
    sentiment_performance = sentiment_performance_analysis(merged_df)
    
    # Trader analysis
    trader_performance = trader_analysis(historical_df)
    
    # Generate insights and recommendations
    insights, recommendations = generate_insights(merged_df, correlation_matrix, sentiment_performance, trader_performance)
    
    # Create visualizations
    fig = create_visualizations(merged_df, fear_greed_df, historical_df)
    
    print("\n" + "=" * 50)
    print("ANALYSIS COMPLETE!")
    print("Files generated: trading_sentiment_analysis.png")
    print("=" * 50)
    
    return {
        'merged_data': merged_df,
        'correlations': correlation_matrix,
        'sentiment_performance': sentiment_performance,
        'trader_performance': trader_performance,
        'insights': insights,
        'recommendations': recommendations
    }

if __name__ == "__main__":
    results = main()

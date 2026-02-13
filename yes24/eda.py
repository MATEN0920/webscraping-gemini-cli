import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import koreanize_matplotlib
from loguru import logger
from wordcloud import WordCloud
import numpy as np
import os

def perform_eda(file_path="yes24/data/yes24_ai.csv"):
    logger.info(f"Starting EDA for {file_path}")

    # 1. Load Data
    try:
        df = pd.read_csv(file_path, encoding='utf-8-sig')
        logger.info("Data loaded successfully.")
        logger.debug(f"DataFrame head:\n{df.head()}")
        logger.debug(f"DataFrame info:\n{df.info()}")
    except FileNotFoundError:
        logger.error(f"Error: {file_path} not found. Please ensure the scraper has run and generated the CSV.")
        return

    # Data Cleaning and Preparation
    def clean_pub_date(date_str):
        if pd.isna(date_str):
            return date_str
        date_str = str(date_str).replace('년 ', '-').replace('월', '-').replace('일', '').strip()
        if date_str.endswith('-'):
            date_str += '01'
        return date_str
        
    df['발행일'] = df['발행일'].apply(clean_pub_date)
    df['발행일'] = pd.to_datetime(df['발행일'], errors='coerce')

    df['정가'] = df['정가'].astype(str).str.replace(',', '', regex=False)
    df['정가'] = pd.to_numeric(df['정가'], errors='coerce')
    
    df['판매가'] = df['판매가'].astype(str).str.replace(',', '', regex=False)
    df['판매가'] = pd.to_numeric(df['판매가'], errors='coerce')
    
    df['리뷰수'] = df['리뷰수'].astype(str).str.replace(',', '', regex=False)
    df['리뷰수'] = pd.to_numeric(df['리뷰수'], errors='coerce')
    
    df['판매지수'] = df['판매지수'].astype(str).str.replace(',', '', regex=False)
    df['판매지수'] = pd.to_numeric(df['판매지수'], errors='coerce')

    # Drop rows with NaN values in critical columns if necessary
    df.dropna(subset=['정가', '판매가', '리뷰수', '판매지수', '발행일'], inplace=True)
    logger.info("Data cleaned and prepared.")
    
    # Ensure data directory exists for plots
    os.makedirs("yes24/data", exist_ok=True)

    # 2. Generate Statistical Summaries (as per agent_eda_yes24.md)
    logger.info("Generating statistical summaries...")
    numeric_summary = df[['정가', '판매가', '리뷰수']].describe()
    publication_date_summary = df['발행일'].describe()
    
    logger.info(f"Numeric Data Summary:\n{numeric_summary}")
    logger.info(f"Publication Date Summary:\n{publication_date_summary}")


    # 3. Visualizations

    # 3.1 판매가 분포
    plt.figure(figsize=(10, 6))
    sns.histplot(df['판매가'], bins=30, kde=True)
    plt.title('판매가 분포', fontsize=15)
    plt.xlabel('판매가', fontsize=12)
    plt.ylabel('도서 수', fontsize=12)
    plt.grid(axis='y', alpha=0.75)
    plt.savefig('yes24/data/price_distribution.png')
    plt.close()
    logger.info("Generated 'price_distribution.png'")

    # 3.2 상위 15개 출판사
    plt.figure(figsize=(12, 7))
    top_publishers = df['출판사'].value_counts().head(15)
    sns.barplot(x=top_publishers.index, y=top_publishers.values)
    plt.title('상위 15개 출판사', fontsize=15)
    plt.xlabel('출판사', fontsize=12)
    plt.ylabel('도서 수', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig('yes24/data/top_publishers.png')
    plt.close()
    logger.info("Generated 'top_publishers.png'")

    # 3.3 리뷰 수와 판매지수 관계
    plt.figure(figsize=(10, 6))
    sns.scatterplot(x=df['리뷰수'], y=df['판매지수'], alpha=0.6)
    plt.title('리뷰 수와 판매지수 관계', fontsize=15)
    plt.xlabel('리뷰 수', fontsize=12)
    plt.ylabel('판매지수', fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.savefig('yes24/data/sales_reviews_scatter.png')
    plt.close()
    logger.info("Generated 'sales_reviews_scatter.png'")

    # 3.4 판매가와 판매지수 관계
    plt.figure(figsize=(10, 6))
    sns.scatterplot(x=df['판매가'], y=df['판매지수'], alpha=0.6)
    plt.title('판매가와 판매지수 관계', fontsize=15)
    plt.xlabel('판매가', fontsize=12)
    plt.ylabel('판매지수', fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.savefig('yes24/data/sales_price_scatter.png')
    plt.close()
    logger.info("Generated 'sales_price_scatter.png'")

    # 3.5 월별 출간 도서 수 트렌드
    plt.figure(figsize=(12, 7))
    df['출간월'] = df['발행일'].dt.to_period('M')
    monthly_counts = df['출간월'].value_counts().sort_index()
    monthly_counts.index = monthly_counts.index.astype(str) # Convert PeriodIndex to string for plotting
    
    sns.lineplot(x=monthly_counts.index, y=monthly_counts.values, marker='o')
    plt.title('월별 출간 도서 수 트렌드', fontsize=15)
    plt.xlabel('월', fontsize=12)
    plt.ylabel('출간 도서 수', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    plt.savefig('yes24/data/publication_trend.png')
    plt.close()
    logger.info("Generated 'publication_trend.png'")

    # 3.6 책 제목 워드클라우드
    text = " ".join(df['제목'].dropna().astype(str))
    wordcloud = WordCloud(
        font_path='C:/Windows/Fonts/malgun.ttf', # 윈도우 한글 폰트 경로
        background_color='white',
        width=800, height=400
    ).generate(text)
    
    plt.figure(figsize=(12, 6))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis('off')
    plt.title('책 제목 워드클라우드', fontsize=15)
    plt.savefig('yes24/data/title_wordcloud.png')
    plt.close()
    logger.info("Generated 'title_wordcloud.png'")

    logger.info("EDA completed successfully.")

if __name__ == "__main__":
    # Configure Loguru to save logs to a file
    logger.add("yes24/log/eda_{time}.log", rotation="500 MB")
    perform_eda()

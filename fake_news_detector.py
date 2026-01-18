import requests
from newspaper import Article
from transformers import pipeline

class FakeNewsDetector:
    def __init__(self, model_name="facebook/bart-large-mnli"):
        # Using zero-shot classification for fake news detection
        self.classifier = pipeline("zero-shot-classification", model=model_name)
        self.candidate_labels = ["real news", "fake news"]

    def predict(self, text):
        result = self.classifier(text, candidate_labels=self.candidate_labels, truncation=True)
        label = result['labels'][0]
        score = result['scores'][0]
        if label == 'fake news':
            return "Fake", score
        else:
            return "Real", score

    def search_and_predict(self, topic):
        # Define official sources
        sources = [
            "https://www.bbc.com/news",
            "https://www.cnn.com",
            "https://www.reuters.com",
            "https://www.nytimes.com",
            "https://www.theguardian.com"
        ]
        articles_found = []

        for source in sources:
            try:
                # Use newspaper to search for articles (simplified, in practice use API or scrape)
                # For demo, we'll simulate by searching for topic in source
                search_url = f"{source}/search?q={topic.replace(' ', '+')}"
                response = requests.get(search_url, timeout=10)
                if response.status_code == 200:
                    # Extract article links (simplified)
                    # In real implementation, parse HTML for article links
                    # For now, assume we get one article per source
                    article_url = f"{source}/article-about-{topic.replace(' ', '-')}"  # Placeholder
                    article = Article(article_url)
                    article.download()
                    article.parse()
                    if article.text:
                        prediction, confidence = self.predict(article.text)
                        articles_found.append({
                            'source': source,
                            'title': article.title,
                            'url': article_url,
                            'prediction': prediction,
                            'confidence': confidence
                        })
            except Exception as e:
                print(f"Error fetching from {source}: {e}")

        # If no articles found, predict on the topic itself as text
        if not articles_found:
            prediction, confidence = self.predict(topic)
            articles_found.append({
                'source': 'Direct Text Analysis',
                'title': topic,
                'url': 'N/A',
                'prediction': prediction,
                'confidence': confidence
            })

        return articles_found

if __name__ == "__main__":
    detector = FakeNewsDetector()
    topic = input("Enter the news topic to search and check: ")
    if topic.strip():
        results = detector.search_and_predict(topic)
        if results:
            for result in results:
                print(f"Source: {result['source']}")
                print(f"Title: {result['title']}")
                print(f"Prediction: {result['prediction']}, Confidence: {result['confidence']:.2f}")
                print(f"URL: {result['url']}")
                print("-" * 50)
        else:
            print("No articles found.")
    else:
        print("No topic entered.")

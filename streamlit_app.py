import streamlit as st
from src.fake_news_detector import FakeNewsDetector
from src.deepfake_detector import DeepfakeDetector
import tempfile
import os
import requests
from bs4 import BeautifulSoup
from newspaper import Article

# Page configuration
st.set_page_config(
    page_title="Fake News & Deepfake Detector",
    page_icon="🕵️‍♂️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for beautiful theme
st.markdown("""
<style>
    /* Main background and text colors */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    
    /* Title styling */
    .title {
        color: #ffffff;
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        margin-bottom: 2rem;
    }
    
    /* Card-like containers */
    .stButton>button {
        background: linear-gradient(45deg, #FF6B6B, #4ECDC4);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 10px 20px;
        font-weight: bold;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.3);
    }
    
    /* Input fields */
    .stTextInput>div>div>input, .stTextArea>div>div>textarea {
        background-color: rgba(255,255,255,0.9);
        color: #333;
        border-radius: 10px;
        border: 2px solid #4ECDC4;
    }
    
    /* Radio buttons */
    .stRadio>div {
        background-color: rgba(255,255,255,0.1);
        border-radius: 15px;
        padding: 20px;
        backdrop-filter: blur(10px);
    }
    
    /* Success and error messages */
    .stSuccess, .stError {
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
    }
    
    /* Sidebar */
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #2c3e50 0%, #34495e 100%);
        color: white;
    }
    
    /* Divider */
    .stDivider {
        margin: 2rem 0;
        border-color: rgba(255,255,255,0.3);
    }
    
    /* Loading animation */
    .stSpinner > div > div {
        border-color: #FF6B6B transparent transparent transparent;
    }
</style>
""", unsafe_allow_html=True)

# Title with emoji
st.markdown('<h1 class="title">🕵️‍♂️ Fake News & Deepfake Detection System</h1>', unsafe_allow_html=True)

st.write("Loading detectors...")
fake_detector = FakeNewsDetector()
deepfake_detector = DeepfakeDetector()
st.write("Detectors loaded successfully.")

option = st.selectbox("Choose detection type", ["Text (Fake News)", "Video (Deepfake)"])

if option == "Text (Fake News)":
    input_type = st.radio("Input type", ["Enter text", "Enter URL", "Search topic on official websites"])
    if input_type == "Enter text":
        text = st.text_area("Enter news text")
        if st.button("Detect"):
            if text:
                st.write(f"Entered text: {text}")
                label, score = fake_detector.predict(text)
                st.write(f"Prediction: {label}")
                st.write(f"Confidence: {score:.2f}")
            else:
                st.error("Please enter text")
    elif input_type == "Enter URL":
        url = st.text_input("Enter news article URL")
        if st.button("Detect from URL"):
            if url:
                with st.spinner("Extracting text from URL..."):
                    try:
                        # Try newspaper first
                        article = Article(url)
                        article.download()
                        article.parse()

                        if article.text and len(article.text.strip()) > 100:
                            article_text = article.text
                        else:
                            # Fallback to BeautifulSoup
                            response = requests.get(url, timeout=15, headers={
                                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                            })
                            soup = BeautifulSoup(response.content, 'html.parser')

                            # Remove script and style elements
                            for script in soup(["script", "style"]):
                                script.extract()

                            # Extract text from common article elements
                            article_text = ''
                            selectors = ['article', '.article-body', '.story-body', '.content', 'main', '.post-content']
                            for selector in selectors:
                                elements = soup.select(selector)
                                if elements:
                                    for element in elements:
                                        article_text += element.get_text(separator=' ', strip=True) + ' '
                                    break

                            # If no specific selectors work, try common tags
                            if not article_text.strip():
                                for tag in soup.find_all(['p', 'h1', 'h2', 'h3', 'div']):
                                    text = tag.get_text(strip=True)
                                    if len(text) > 50:  # Only include substantial paragraphs
                                        article_text += text + ' '

                        # Clean and validate extracted text
                        article_text = ' '.join(article_text.split())  # Remove extra whitespace

                        if article_text and len(article_text.strip()) > 100:
                            st.success("Text extracted successfully!")
                            st.write(f"**URL:** {url}")
                            st.write("**Extracted text preview:**", article_text[:500] + "..." if len(article_text) > 500 else article_text)

                            # Show article title if available
                            title = article.title if hasattr(article, 'title') and article.title else soup.title.string if soup.title else "Article"
                            st.write(f"**Title:** {title}")

                            label, score = fake_detector.predict(article_text.strip())
                            st.write(f"**Prediction:** {label}")
                            st.write(f"**Confidence:** {score:.2f}")

                            # Add visual indicator
                            if label == "Real":
                                st.success(f"✅ This appears to be REAL news (Confidence: {score:.2f})")
                            else:
                                st.error(f"❌ This appears to be FAKE news (Confidence: {score:.2f})")
                        else:
                            st.error("Could not extract sufficient text from the URL. The page might be protected, require login, or not be a news article.")

                    except requests.exceptions.RequestException as e:
                        st.error(f"Network error: Could not access the URL. {str(e)}")
                    except Exception as e:
                        st.error(f"Error processing URL: {str(e)}")
            else:
                st.error("Please enter a URL")
    elif input_type == "Search topic on official websites":
        search_option = st.radio("Choose input type for search/detection", ["Search by topic", "Enter URL", "Enter text"])
        if search_option == "Search by topic":
            topic = st.text_input("Enter news topic to search and check")
            if st.button("Search and Detect"):
                if topic:
                    st.write(f"Entered topic: {topic}")
                    results = fake_detector.search_and_predict(topic)
                    for result in results:
                        st.write(f"**Source:** {result['source']}")
                        st.write(f"**Title:** {result['title']}")
                        st.write(f"**Prediction:** {result['prediction']}, Confidence: {result['confidence']:.2f}")
                        if result['url'] != 'N/A':
                            st.markdown(f"**URL:** [Open article]({result['url']})")
                        else:
                            st.write(f"**URL:** {result['url']}")
                        st.divider()
                else:
                    st.error("Please enter a topic")
        elif search_option == "Enter URL":
            url = st.text_input("Enter news article URL to extract and detect")
            if st.button("Extract and Detect from URL"):
                if url:
                    try:
                        article = Article(url)
                        article.download()
                        article.parse()
                        article_text = article.text
                        if article_text.strip():
                            st.write(f"Entered URL: {url}")
                            st.write("Extracted text preview:", article_text[:500] + "...")
                            label, score = fake_detector.predict(article_text.strip())
                            st.write(f"Prediction: {label}")
                            st.write(f"Confidence: {score:.2f}")
                        else:
                            st.error("Could not extract text from the URL")
                    except Exception as e:
                        st.error(f"Error fetching URL: {str(e)}")
                else:
                    st.error("Please enter a URL")
        elif search_option == "Enter text":
            text = st.text_area("Enter news text to detect")
            if st.button("Detect Text"):
                if text:
                    st.write(f"Entered text: {text}")
                    label, score = fake_detector.predict(text)
                    st.write(f"Prediction: {label}")
                    st.write(f"Confidence: {score:.2f}")
                else:
                    st.error("Please enter text")

elif option == "Video (Deepfake)":
    uploaded_file = st.file_uploader("Upload video", type=['mp4', 'avi', 'mov'])
    if uploaded_file and st.button("Detect"):
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
            tmp_file.write(uploaded_file.read())
            video_path = tmp_file.name
        label, score = deepfake_detector.predict_video(video_path)
        os.unlink(video_path)
        st.write(f"Prediction: {label}")
        st.write(f"Confidence: {score:.2f}")

# =============================================================
# EPPO AI & Automation Survey Analysis
# =============================================================
# SETUP: Run this in your terminal first:
#
#   pip install pandas matplotlib seaborn vaderSentiment nrclex
#               wordcloud spacy textblob openpyxl
#   python -m spacy download en_core_web_sm
# =============================================================

# ── Cell 1: Imports ──────────────────────────────────────────
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from nrclex import NRCLex
from textblob import TextBlob
from wordcloud import WordCloud
import warnings
warnings.filterwarnings("ignore")

print("✅ All libraries loaded.")


# ── Cell 2: Load Data ─────────────────────────────────────────
df = pd.read_csv("survey_collection.csv")

# Normalize column names (lowercase, strip spaces)
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

print(f"✅ Loaded {len(df)} responses with {len(df.columns)} columns.")
print("\nColumns found:")
for c in df.columns:
    print(f"  • {c}")


# ── Cell 3: Quick Peek ────────────────────────────────────────
df.head(3)


# ── Cell 4: Demographics Overview ─────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Survey Respondents Overview", fontsize=16, fontweight="bold")

# Roles
role_counts = df["role"].value_counts()
axes[0].barh(role_counts.index, role_counts.values, color="#4C72B0")
axes[0].set_title("Responses by Role")
axes[0].set_xlabel("Count")

# Divisions
div_counts = df["operation_team_division"].value_counts()
axes[1].barh(div_counts.index, div_counts.values, color="#DD8452")
axes[1].set_title("Responses by Division")
axes[1].set_xlabel("Count")

plt.tight_layout()
plt.savefig("demographics.png", dpi=150)
plt.show()
print("✅ Demographics chart saved.")


# ── Cell 5: AI Tool Usage Ratings ─────────────────────────────
rating_cols = {
    "microsoft_copilot_tool_rating_1_to_5":    "MS Copilot",
    "slack_ai_tool_rating_1_to_5":             "Slack AI",
    "zoom_smart_recordings_tool_rating_1_to_5":"Zoom Smart Rec.",
    "zapier_tool_rating_1_to_5":               "Zapier",
    "paramount_ai_visual_search_tool_rating_1_to_5": "Paramount AI Search",
    "adobe_creative_cloud_ai_tool_rating_1_to_5":    "Adobe CC AI",
}

ratings_df = df[list(rating_cols.keys())].rename(columns=rating_cols)

# Average ratings bar chart
avg_ratings = ratings_df.mean().sort_values(ascending=False)

fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.bar(avg_ratings.index, avg_ratings.values, color=sns.color_palette("muted", len(avg_ratings)))
ax.set_ylim(0, 5)
ax.set_ylabel("Avg Rating (0–5)")
ax.set_title("Average AI Tool Usage Ratings")
ax.yaxis.set_major_locator(mticker.MultipleLocator(1))
for bar, val in zip(bars, avg_ratings.values):
    ax.text(bar.get_x() + bar.get_width()/2, val + 0.05, f"{val:.2f}", ha="center", fontsize=9)
plt.xticks(rotation=20, ha="right")
plt.tight_layout()
plt.savefig("tool_ratings.png", dpi=150)
plt.show()

# Heatmap: each respondent vs each tool
fig, ax = plt.subplots(figsize=(12, 6))
sns.heatmap(
    ratings_df.T,
    annot=True, fmt=".0f", cmap="YlGnBu",
    linewidths=0.5, ax=ax,
    xticklabels=[f"R{i+1}" for i in range(len(df))],
)
ax.set_title("Tool Usage Heatmap (Per Respondent)")
ax.set_xlabel("Respondent")
plt.tight_layout()
plt.savefig("tool_heatmap.png", dpi=150)
plt.show()
print("✅ Rating charts saved.")


# ── Cell 6: VADER — Simple Sentiment Scoring ──────────────────
# Positive / Neutral / Negative label for each free-text column

vader = SentimentIntensityAnalyzer()

FREE_TEXT_COLS = [
    "workflow_blockers",
    "client_workflow_related_questions",
    "everyday_tasks_automate-ai_wish",
    "workflow_optimization_with_ai",
    "ai-brain_storm",
    "clarification_of_workflow_blockers",
    "fave_paramount_approved_ai_tools",
    "least_fave_paramount_approved_ai_tools",
    "ai_automation_tool_wish_list",
    "client_requests_paramount_approved_ai_tools",
]

# Keep only cols that exist in the dataframe
FREE_TEXT_COLS = [c for c in FREE_TEXT_COLS if c in df.columns]

def vader_label(text):
    if pd.isna(text) or str(text).strip() == "":
        return "neutral", 0.0
    score = vader.polarity_scores(str(text))["compound"]
    if score >= 0.05:
        return "positive", round(score, 3)
    elif score <= -0.05:
        return "negative", round(score, 3)
    else:
        return "neutral", round(score, 3)

for col in FREE_TEXT_COLS:
    df[[f"{col}_sentiment", f"{col}_score"]] = df[col].apply(
        lambda x: pd.Series(vader_label(x))
    )

print("✅ VADER sentiment columns added.")
df[[c for c in df.columns if c.endswith("_sentiment")]].head(3)


# ── Cell 7: Sentiment Summary Chart ───────────────────────────
sentiment_summary = {}
for col in FREE_TEXT_COLS:
    sc = f"{col}_sentiment"
    if sc in df.columns:
        counts = df[sc].value_counts()
        sentiment_summary[col.replace("_", " ").title()] = counts

summary_df = pd.DataFrame(sentiment_summary).T.fillna(0)
for lbl in ["positive", "neutral", "negative"]:
    if lbl not in summary_df.columns:
        summary_df[lbl] = 0

summary_df = summary_df[["positive", "neutral", "negative"]]

ax = summary_df.plot(
    kind="barh", stacked=True, figsize=(12, 7),
    color=["#2ecc71", "#95a5a6", "#e74c3c"]
)
ax.set_title("Sentiment Distribution Across Free-Text Questions", fontsize=14, fontweight="bold")
ax.set_xlabel("Number of Responses")
ax.legend(title="Sentiment", bbox_to_anchor=(1.01, 1))
plt.tight_layout()
plt.savefig("sentiment_distribution.png", dpi=150)
plt.show()
print("✅ Sentiment chart saved.")


# ── Cell 8: NRCLex — Detailed Emotion Analysis ────────────────
# Detects: joy, trust, fear, surprise, sadness, disgust, anger, anticipation

def get_emotions(text):
    if pd.isna(text) or str(text).strip() == "":
        return {}
    emotion = NRCLex(str(text))
    return emotion.raw_emotion_scores

EMOTION_COLS = ["workflow_blockers", "ai-brain_storm", "ai_automation_tool_wish_list"]
EMOTION_COLS = [c for c in EMOTION_COLS if c in df.columns]

emotion_results = {}
for col in EMOTION_COLS:
    all_emotions = df[col].apply(get_emotions)
    emotion_df = pd.DataFrame(list(all_emotions)).fillna(0)
    emotion_results[col] = emotion_df.mean().sort_values(ascending=False)

# Plot one chart per column
for col, emo_series in emotion_results.items():
    fig, ax = plt.subplots(figsize=(9, 4))
    emo_series.plot(kind="bar", ax=ax, color=sns.color_palette("husl", len(emo_series)))
    ax.set_title(f"Emotion Profile: {col.replace('_', ' ').title()}", fontsize=13)
    ax.set_ylabel("Avg Emotion Score")
    ax.set_xlabel("Emotion")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(f"emotions_{col}.png", dpi=150)
    plt.show()

print("✅ Emotion charts saved.")


# ── Cell 9: Topic-Based Sentiment (Aspect-Based) ───────────────
# We look for EPPO-specific topics in free text, then score each mention

TOPICS = {
    "Media Access":        ["media access", "transfer", "upload", "download"],
    "Archiving":           ["archiv", "storage", "drive", "backup"],
    "Review & Approval":   ["review", "approval", "approve", "feedback"],
    "Scheduling":          ["schedul", "booking", "station", "space"],
    "AI Search":           ["ai search", "visual search", "search", "discover"],
    "Live / Streaming":    ["live", "stream", "clip", "publish"],
    "Graphics":            ["graphic", "animation", "finish", "version"],
    "Automation":          ["automat", "zapier", "workflow", "repeat"],
    "Copilot / Slack AI":  ["copilot", "slack ai", "slack"],
}

def topic_sentiment(text):
    """Return dict of {topic: compound_score} for topics found in text."""
    if pd.isna(text):
        return {}
    text_lower = str(text).lower()
    results = {}
    for topic, keywords in TOPICS.items():
        if any(kw in text_lower for kw in keywords):
            score = vader.polarity_scores(text_lower)["compound"]
            results[topic] = round(score, 3)
    return results

# Combine all free-text columns into one string per respondent
df["all_text"] = df[FREE_TEXT_COLS].fillna("").agg(" ".join, axis=1)

topic_scores_list = df["all_text"].apply(topic_sentiment)
topic_scores_df = pd.DataFrame(list(topic_scores_list)).fillna(0)

# Average topic sentiment
avg_topic = topic_scores_df.mean().sort_values()

fig, ax = plt.subplots(figsize=(10, 6))
colors = ["#e74c3c" if v < 0 else "#2ecc71" for v in avg_topic.values]
ax.barh(avg_topic.index, avg_topic.values, color=colors)
ax.axvline(0, color="black", linewidth=0.8, linestyle="--")
ax.set_title("Topic-Based Sentiment (Avg VADER Score per Topic)", fontsize=13, fontweight="bold")
ax.set_xlabel("Avg Compound Score  (negative ← 0 → positive)")
plt.tight_layout()
plt.savefig("topic_sentiment.png", dpi=150)
plt.show()
print("✅ Topic sentiment chart saved.")


# ── Cell 10: Word Cloud — AI Brainstorm ───────────────────────
brainstorm_col = "ai-brain_storm" if "ai-brain_storm" in df.columns else None

if brainstorm_col:
    combined_text = " ".join(df[brainstorm_col].dropna().astype(str))
    wc = WordCloud(
        width=900, height=450,
        background_color="white",
        colormap="Blues",
        max_words=80,
        collocations=False,
    ).generate(combined_text)

    plt.figure(figsize=(12, 6))
    plt.imshow(wc, interpolation="bilinear")
    plt.axis("off")
    plt.title("AI Brainstorm — Most Common Words", fontsize=14, fontweight="bold")
    plt.tight_layout()
    plt.savefig("wordcloud_brainstorm.png", dpi=150)
    plt.show()
    print("✅ Word cloud saved.")
else:
    print("⚠️ AI Brainstorm column not found — skipping word cloud.")


# ── Cell 11: Export Results ────────────────────────────────────
output_cols = (
    ["first_name", "last_name", "role", "operation_team_division"]
    + [c for c in df.columns if c.endswith("_sentiment") or c.endswith("_score")]
)
output_cols = [c for c in output_cols if c in df.columns]

df[output_cols].to_csv("survey_sentiment_results.csv", index=False)
print("✅ Results exported to survey_sentiment_results.csv")

print("\n🎉 Analysis complete! Files saved:")
for f in [
    "demographics.png", "tool_ratings.png", "tool_heatmap.png",
    "sentiment_distribution.png", "topic_sentiment.png",
    "wordcloud_brainstorm.png", "survey_sentiment_results.csv"
]:
    print(f"  📄 {f}")

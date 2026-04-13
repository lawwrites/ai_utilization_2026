# ── AI Tool Interest Analysis ─────────────────────────────────
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
from wordcloud import WordCloud

# ── Load Data ─────────────────────────────────────────────────
ai_tool = pd.read_csv('data/ai_tool_interest_cleaned.csv')


# ── Helper: split comma-separated column into counts ──────────
def get_counts(df, column, top_n=10):
    """
    Splits comma-separated values, cleans them,
    filters nulls and empty strings, then counts.
    """
    mask = df[column].notna()                  # exclude nulls
    return (
        df[mask][column]
        .str.split(',')                        # split by comma
        .explode()                             # one value per row
        .str.strip()                           # remove extra spaces
        .loc[lambda x: x != '']               # remove empty strings
        .value_counts()                        # count each tool
        .head(top_n)
    )


# ── Helper: add bar labels ─────────────────────────────────────
def add_bar_labels(ax, values, text_color=PARAMOUNT_NAVY):
    for i, val in enumerate(values):
        ax.text(val + 0.1, i, str(val), va='center',
                fontsize=9, color=text_color)


# ── Chart 1: Most Essential Tools ────────────────────────────
essential_counts = get_counts(ai_tool, 'essential_workflow_tools')

fig, ax = plt.subplots(figsize=(12, 6))
sns.barplot(x=essential_counts.values, y=essential_counts.index,
            color=PARAMOUNT_ROYAL, ax=ax)
ax.set_title('What Tools Are Most Essential to the Work?',
             fontsize=14, fontweight='bold', color=PARAMOUNT_NAVY)
ax.set_xlabel('Number of Mentions')
ax.set_ylabel('Tool')
add_bar_labels(ax, essential_counts.values)
plt.tight_layout()
plt.savefig(f'{GRAPHICS_DIR}/ai_chart1_essential_tools.png', dpi=150)
plt.show()
print('✅ Chart 1 saved.')


# ── Chart 2: Most vs Least Used Tools — Side by Side ─────────
fave_counts  = get_counts(ai_tool, 'fave_paramount_approved_ai_tools')
least_counts = get_counts(ai_tool, 'least_fave_paramount_approved_ai_tools')

# Get all unique tools across both columns so bars align
all_tools = list(set(fave_counts.index) | set(least_counts.index))

# Reindex both series to include all tools — fill missing with 0
fave_aligned  = fave_counts.reindex(all_tools, fill_value=0).sort_values(ascending=False)
least_aligned = least_counts.reindex(all_tools, fill_value=0)

# Sort by most liked descending
fave_aligned  = fave_aligned.sort_values(ascending=False)
least_aligned = least_aligned.reindex(fave_aligned.index)  # match sort order

fig, axes = plt.subplots(1, 2, figsize=(18, 7))
fig.suptitle('What Tools Do Teammates Use the Most vs. the Least?',
             fontsize=15, fontweight='bold', color=PARAMOUNT_NAVY)

# Most liked — left chart
sns.barplot(x=fave_aligned.values, y=fave_aligned.index,
            color=PARAMOUNT_ROYAL, ax=axes[0])
axes[0].set_title('Most Used / Liked', fontsize=13,
                  fontweight='bold', color=PARAMOUNT_NAVY)
axes[0].set_xlabel('Number of Mentions')
axes[0].set_ylabel('Tool')
add_bar_labels(axes[0], fave_aligned.values)

# Least liked — right chart
sns.barplot(x=least_aligned.values, y=least_aligned.index,
            color=PARAMOUNT_STEEL, ax=axes[1])
axes[1].set_title('Least Used / Liked', fontsize=13,
                  fontweight='bold', color=PARAMOUNT_NAVY)
axes[1].set_xlabel('Number of Mentions')
axes[1].set_ylabel('')                         # no y label needed — same tools
add_bar_labels(axes[1], least_aligned.values)

plt.tight_layout()
plt.savefig(f'{GRAPHICS_DIR}/ai_chart2_most_vs_least.png', dpi=150)
plt.show()
print('✅ Chart 2 saved.')


# ── Chart 3: Tools Teammates Wish For ─────────────────────────
wish_counts = get_counts(ai_tool, 'ai_automation_tool_wish_list')

# Combine all text for word cloud
wish_text = ' '.join(
    ai_tool['ai_automation_tool_wish_list']
    .dropna()
    .astype(str)
)

# Word cloud + bar side by side
fig, axes = plt.subplots(1, 2, figsize=(18, 7))
fig.suptitle('What Tools Do Teammates Wish They Had Access To?',
             fontsize=15, fontweight='bold', color=PARAMOUNT_NAVY)

# Word cloud — left
wc = WordCloud(
    width=700, height=450,
    background_color=PARAMOUNT_WHITE,
    colormap='Blues',
    max_words=60,
    collocations=False,
).generate(wish_text)
axes[0].imshow(wc, interpolation='bilinear')
axes[0].axis('off')
axes[0].set_title('Wish List — Word Cloud', fontsize=13,
                  fontweight='bold', color=PARAMOUNT_NAVY)

# Bar chart — right
sns.barplot(x=wish_counts.values, y=wish_counts.index,
            color=PARAMOUNT_NAVY, ax=axes[1])
axes[1].set_title('Wish List — Top Mentions', fontsize=13,
                  fontweight='bold', color=PARAMOUNT_NAVY)
axes[1].set_xlabel('Number of Mentions')
axes[1].set_ylabel('Tool')
add_bar_labels(axes[1], wish_counts.values)

plt.tight_layout()
plt.savefig(f'{GRAPHICS_DIR}/ai_chart3_wish_list.png', dpi=150)
plt.show()
print('✅ Chart 3 saved.')


# ── Chart 4: Tools Clients Request ───────────────────────────
client_counts = get_counts(ai_tool, 'client_requests_paramount_approved_ai_tools')

fig, ax = plt.subplots(figsize=(12, 6))
sns.barplot(x=client_counts.values, y=client_counts.index,
            color=PARAMOUNT_SILVER, ax=ax)
ax.set_title('What Tools Do Clients Request or Ask About?',
             fontsize=14, fontweight='bold', color=PARAMOUNT_NAVY)
ax.set_xlabel('Number of Mentions')
ax.set_ylabel('Tool')
add_bar_labels(ax, client_counts.values)
plt.tight_layout()
plt.savefig(f'{GRAPHICS_DIR}/ai_chart4_client_requests.png', dpi=150)
plt.show()
print('✅ Chart 4 saved.')

print('\n🎉 All AI Tool Interest charts complete!')
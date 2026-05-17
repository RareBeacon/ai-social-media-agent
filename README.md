# 📱 Social Media Automation Agent

> Writes platform-native content for Twitter/X, LinkedIn, and Instagram, builds a weekly content calendar, and schedules everything to Buffer — automatically.

## What It Does
Tell it your brand and niche. It generates posts optimized for each platform's culture, hooks, and algorithm — not generic recycled content. Then schedules everything so you never have to think about posting again.

**Pipeline:** `Topic/Brand Config → Platform-specific Content Generation → SEO/Hook Scoring → Buffer API Scheduling → Weekly Calendar Export`

## Real-World Impact
- 5 posts/day across 3 platforms = 105 pieces of content/week on autopilot
- Platform-native writing (Twitter ≠ LinkedIn ≠ Instagram)
- Repurposes top content across platforms automatically

## Tech Stack
| Tool | Role |
|------|------|
| OpenAI GPT-4o | Platform-specific content generation |
| Buffer API | Post scheduling |
| Python | Content calendar orchestration |

## Setup
```bash
pip install openai requests
export OPENAI_API_KEY=your_key
export BUFFER_ACCESS_TOKEN=your_token   # optional, for scheduling
export BUFFER_TWITTER_ID=your_id        # optional
export BUFFER_LINKEDIN_ID=your_id       # optional

python agent.py
```

## What Gets Generated

**Twitter/X:** Hook-first tweets, threads, hot takes, numbered lists — under 280 chars, no generic advice.

**LinkedIn:** Story-driven posts with line breaks, thought leadership, case studies — 150–300 words, 3–5 hashtags.

**Instagram:** Carousel captions, slide titles, hashtag sets (20–30 tags), strong CTAs.

## Content Repurposing
```python
# Turn a LinkedIn post into a Twitter thread
repurpose_content(linkedin_post, from_platform="linkedin", to_platform="twitter")
```

---
**Built by Philip** | AI Agents & Automation Specialist

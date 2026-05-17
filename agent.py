"""
Social Media Automation Agent
===============================
Generates platform-specific content (Twitter/X, LinkedIn, Instagram),
maintains consistent brand voice, schedules posts via Buffer API,
and adapts top-performing content across platforms.

Real-world use: Founders, agencies, creators, brands posting daily.
"""

import os, json
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional
from openai import OpenAI
import requests

client       = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
BUFFER_TOKEN = os.getenv("BUFFER_ACCESS_TOKEN")


# ── BRAND / ACCOUNT CONFIG ────────────────────────────────────────────────────

BRAND = {
    "name":        "Philip | AI & Web Design",
    "niche":       "AI agents, automation, web design for businesses",
    "audience":    "Business owners, entrepreneurs, startup founders, marketers",
    "tone":        "Expert but approachable. Direct. No fluff. Shares real insights not recycled tips.",
    "content_pillars": [
        "AI Automation (how AI is changing business)",
        "Web Design Tips (design that converts)",
        "Behind the Scenes (real client work, real results)",
        "Business & Marketing (growth tactics that work)",
        "Personal Brand (thoughts, opinions, hot takes)",
    ],
    "avoid":       "Buzzwords, vague motivational content, engagement bait questions, overly promotional posts",
    "cta_goal":    "Drive DMs, website visits, and bookings",
}

BUFFER_PROFILE_IDS = {
    "twitter":   os.getenv("BUFFER_TWITTER_ID"),
    "linkedin":  os.getenv("BUFFER_LINKEDIN_ID"),
    "instagram": os.getenv("BUFFER_INSTAGRAM_ID"),
}


# ── CONTENT TEMPLATES / FORMATS ───────────────────────────────────────────────

TWITTER_FORMATS = [
    "Hot take",
    "Numbered list (5 things, 3 mistakes, etc.)",
    "Story: before/after",
    "Controversial opinion + reasoning",
    "Tip + example",
    "Client result story",
]

LINKEDIN_FORMATS = [
    "Personal story with business lesson",
    "Step-by-step breakdown",
    "Industry insight with data",
    "Before/after case study",
    "Thought leadership opinion piece",
]

INSTAGRAM_FORMATS = [
    "Carousel: How-to guide",
    "Single image: Quote or stat",
    "Reel concept: Quick tip",
    "Carousel: Myth vs Reality",
]


# ── CONTENT GENERATOR ─────────────────────────────────────────────────────────

def generate_twitter_post(topic: str, format_style: str = None) -> dict:
    """Generate a Twitter/X post with thread option."""
    fmt = format_style or "Choose the most engaging format for this topic"

    prompt = f"""
You are a top-performing Twitter creator. Write a tweet for this topic.

BRAND: {BRAND['name']}
NICHE: {BRAND['niche']}
AUDIENCE: {BRAND['audience']}
TONE: {BRAND['tone']}
AVOID: {BRAND['avoid']}

TOPIC: {topic}
FORMAT: {fmt}

Rules:
- Under 280 characters for single tweet
- Hook in the first line — make them STOP scrolling
- No hashtags unless they add value (max 2)
- Don't end with a generic question
- Real, specific insight — not generic advice

If a thread works better, generate 3-5 tweets numbered 1/, 2/, etc.

Return JSON:
{{
  "type": "single" or "thread",
  "posts": ["tweet 1", "tweet 2", ...],
  "hook_strength": 1-10,
  "estimated_engagement": "low/medium/high",
  "best_time_to_post": "morning/afternoon/evening"
}}
"""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        max_tokens=600,
    )
    return json.loads(response.choices[0].message.content)


def generate_linkedin_post(topic: str, format_style: str = None) -> dict:
    """Generate a LinkedIn post optimized for reach and engagement."""
    fmt = format_style or "Choose the most engaging format"

    prompt = f"""
Write a high-performing LinkedIn post.

BRAND: {BRAND['name']}
NICHE: {BRAND['niche']}
AUDIENCE: {BRAND['audience']}
TONE: {BRAND['tone']}

TOPIC: {topic}
FORMAT: {fmt}

LinkedIn best practices:
- First line MUST make them click "see more" — it's the hook
- Use line breaks generously (1-2 sentences per paragraph on mobile)
- Share a real experience or insight, not just tips
- 150-300 words optimal
- End with 1 specific, non-generic call to action or thought
- Max 3-5 relevant hashtags at the very end
- NO excessive emojis

Return JSON:
{{
  "post": "full post text",
  "hook": "just the first line",
  "word_count": number,
  "hashtags": ["hashtag1", "hashtag2"],
  "engagement_prediction": "low/medium/high",
  "image_suggestion": "what image/graphic would pair well"
}}
"""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        max_tokens=800,
    )
    return json.loads(response.choices[0].message.content)


def generate_instagram_caption(topic: str, post_type: str = "carousel") -> dict:
    """Generate Instagram caption with hook and hashtags."""
    prompt = f"""
Write an Instagram caption for a {post_type} post.

BRAND: {BRAND['name']}
AUDIENCE: {BRAND['audience']}
TOPIC: {topic}

Caption rules:
- Strong first sentence (they see only 2 lines before 'more')
- Conversational, not corporate
- 100-200 words
- Clear CTA (save this, share this, book a call, DM me)
- 20-30 hashtags (mix of large/medium/niche)

If carousel: also provide 7 slide titles (headline only, under 8 words each)

Return JSON:
{{
  "caption": "full caption",
  "hook_line": "first line only",
  "cta": "the call to action",
  "hashtags": ["tag1", "tag2", ...],
  "slide_titles": ["slide 1 title", ...] (if carousel)
}}
"""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        max_tokens=800,
    )
    return json.loads(response.choices[0].message.content)


# ── CONTENT REPURPOSER ────────────────────────────────────────────────────────

def repurpose_content(original_post: str, from_platform: str, to_platform: str) -> str:
    """Adapt a post from one platform to another."""
    platform_rules = {
        "twitter":   "Short, punchy, under 280 chars, hooks, no fluff",
        "linkedin":  "Professional story-driven, 150-300 words, line breaks, hashtags",
        "instagram": "Visual-focused, conversational, lots of hashtags, strong CTA",
        "newsletter": "Longer form, personal, no character limit, intimate tone",
    }

    prompt = f"""
Repurpose this {from_platform} post for {to_platform}.
Don't just reformat — truly adapt it for the platform's culture and user behavior.

Original ({from_platform}):
{original_post}

{to_platform} rules: {platform_rules.get(to_platform, 'Standard post')}

Write the adapted version:
"""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500,
    )
    return response.choices[0].message.content


# ── CONTENT CALENDAR GENERATOR ────────────────────────────────────────────────

def generate_weekly_calendar(week_start: datetime, topics: list[str] = None) -> list[dict]:
    """Generate a full week of posts across all platforms."""
    if not topics:
        # GPT generates relevant topics
        topic_response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": f"""
Generate 5 content topics for this week for a brand in: {BRAND['niche']}
Target audience: {BRAND['audience']}
Content pillars: {', '.join(BRAND['content_pillars'])}

Return JSON: {{"topics": ["topic1", "topic2", "topic3", "topic4", "topic5"]}}
"""}],
            response_format={"type": "json_object"},
            max_tokens=300,
        )
        topics = json.loads(topic_response.choices[0].message.content).get("topics", [])

    schedule = []
    posting_times = {
        "twitter":   "09:00",
        "linkedin":  "08:00",
        "instagram": "18:00",
    }

    for i, topic in enumerate(topics[:5]):
        day = week_start + timedelta(days=i)
        day_str = day.strftime("%A, %B %d")

        print(f"  Generating content for Day {i+1}: {topic[:50]}...")

        # Generate for each platform
        twitter  = generate_twitter_post(topic)
        linkedin = generate_linkedin_post(topic)

        schedule.append({
            "day":     day_str,
            "date":    day.strftime("%Y-%m-%d"),
            "topic":   topic,
            "posts": {
                "twitter":  {"content": twitter["posts"][0] if twitter["posts"] else "", "time": posting_times["twitter"]},
                "linkedin": {"content": linkedin["post"],  "time": posting_times["linkedin"]},
            }
        })

    return schedule


# ── BUFFER SCHEDULER ──────────────────────────────────────────────────────────

def schedule_post_to_buffer(profile_id: str, content: str, scheduled_at: str = None) -> dict:
    """Schedule a post via Buffer API."""
    if not BUFFER_TOKEN:
        return {"status": "skipped", "reason": "No Buffer token"}

    url     = "https://api.bufferapp.com/1/updates/create.json"
    payload = {
        "profile_ids[]": profile_id,
        "text":          content,
        "access_token":  BUFFER_TOKEN,
    }
    if scheduled_at:
        payload["scheduled_at"] = scheduled_at

    r = requests.post(url, data=payload)
    return r.json() if r.ok else {"error": r.text}


def schedule_calendar_to_buffer(schedule: list[dict]):
    """Schedule an entire week of posts to Buffer."""
    total_scheduled = 0

    for day_plan in schedule:
        for platform, post_data in day_plan["posts"].items():
            profile_id = BUFFER_PROFILE_IDS.get(platform)
            if not profile_id:
                continue

            scheduled_time = f"{day_plan['date']}T{post_data['time']}:00Z"
            result = schedule_post_to_buffer(profile_id, post_data["content"], scheduled_time)

            if "id" in result:
                total_scheduled += 1
                print(f"  ✅ Scheduled to {platform}: {post_data['content'][:50]}...")
            else:
                print(f"  ⚠️  Buffer error for {platform}: {result}")

    print(f"\n✅ {total_scheduled} posts scheduled to Buffer")


# ── DEMO ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    topic = "How AI agents are replacing entire SaaS tools for small businesses"

    print("\n🚀 SOCIAL MEDIA AUTOMATION AGENT")
    print("=" * 55)

    print("\n📣 TWITTER:")
    tw = generate_twitter_post(topic, "Hot take")
    for i, post in enumerate(tw["posts"]):
        print(f"  {post}")
    print(f"  Hook strength: {tw['hook_strength']}/10 | Engagement: {tw['estimated_engagement']}")

    print("\n💼 LINKEDIN:")
    li = generate_linkedin_post(topic, "Thought leadership opinion piece")
    print(f"  Hook: {li['hook']}")
    print(f"  Post preview: {li['post'][:200]}...")
    print(f"  Hashtags: {' '.join(li['hashtags'][:5])}")

    print("\n📸 INSTAGRAM:")
    ig = generate_instagram_caption(topic, "carousel")
    print(f"  Hook: {ig['hook_line']}")
    if ig.get("slide_titles"):
        print(f"  Slide titles: {ig['slide_titles']}")

    print("\n📅 GENERATING WEEKLY CALENDAR...")
    week_start = datetime.now()
    calendar   = generate_weekly_calendar(week_start)

    print(f"\n  Generated {len(calendar)} days of content:")
    for day in calendar:
        print(f"  {day['day']}: {day['topic'][:60]}")

    print("\n✅ Social Media Agent complete.")

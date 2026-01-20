"""
Profile Analyzer - Detects AI content, pretentiousness, and generates roasts

Supports two modes for LLM analysis:
1. GitHub Copilot CLI (for local development)
2. GitHub Models API with PAT (for deployment)
"""

import asyncio
import json
import os
import re
import subprocess
import shutil
from typing import Optional


class ProfileAnalyzer:
    """
    Analyzes LinkedIn profile content for various metrics:
    - AI-generated content detection
    - Pretentiousness level
    - Truthfulness/authenticity
    - Slopmaxxing level
    - Congratulation index
    
    Uses GitHub Copilot CLI or GitHub Models API for LLM analysis.
    """
    
    def __init__(self):
        # Check for GitHub token (for API mode)
        self.github_token = os.environ.get("GITHUB_TOKEN")
        
        # Find Copilot CLI binary (for CLI mode)
        self.copilot_path = shutil.which("copilot")
        
        # Determine which mode to use
        # Priority: API mode if token is set, otherwise CLI mode
        if self.github_token:
            self.use_api = True
            print("✓ Using GitHub Models API for LLM analysis")
        elif self.copilot_path:
            self.use_api = False
            print("✓ Using GitHub Copilot CLI for LLM analysis")
        else:
            self.use_api = False
            print("Warning: No GitHub token or Copilot CLI found. LLM analysis will use fallback responses.")
            print("Set GITHUB_TOKEN env var or install Copilot CLI.")
        
        # Linguistic markers for AI detection (based on academic research)
        self.ai_markers = {
            "filler_phrases": [
                "in today's", "it's important to", "at the end of the day",
                "in this day and age", "needless to say", "it goes without saying",
                "when it comes to", "in terms of", "as a matter of fact"
            ],
            "hedging_words": [
                "arguably", "essentially", "basically", "fundamentally",
                "inherently", "intrinsically", "undoubtedly", "undeniably"
            ],
            "transition_overuse": [
                "furthermore", "moreover", "additionally", "consequently",
                "nevertheless", "nonetheless", "subsequently", "accordingly"
            ],
            "verbose_patterns": [
                r"in order to",
                r"due to the fact that",
                r"at this point in time",
                r"for the purpose of",
                r"with regard to",
                r"in the event that"
            ]
        }
        
        # Pretentiousness markers
        self.pretentious_markers = {
            "buzzwords": [
                "synergy", "leverage", "disruption", "paradigm", "ecosystem",
                "holistic", "scalable", "transformative", "innovative", "revolutionary",
                "thought leader", "visionary", "game-changer", "value-add", "stakeholder",
                "empower", "unlock", "drive", "passionate", "thrilled", "excited"
            ],
            "humble_brags": [
                r"people always ask me",
                r"i'm often told",
                r"many people don't know",
                r"i never expected",
                r"humbled and honored",
                r"blessed to announce",
                r"grateful for the opportunity"
            ],
            "anecdotal_patterns": [
                r"years? ago,? i",
                r"when i was",
                r"my journey",
                r"i learned that",
                r"let me tell you",
                r"here'?s? what i learned"
            ]
        }
        
        # Slopmaxxing indicators
        self.slop_markers = {
            "engagement_bait": [
                "agree?", "thoughts?", "what do you think?", "comment below",
                "share if you", "like if you", "repost if", "thread 🧵",
                "here's why", "here's how", "follow for more"
            ],
            "emoji_abuse": r"[🚀💪🔥✨🙏💡🎯👇🧵💼🌟⭐️🎉🤝💰📈🏆👀]",
            "hashtag_spam": r"#[A-Za-z]+",
            "congratulations_spam": [
                "congratulations", "congrats", "so proud", "well deserved",
                "amazing achievement", "incredible journey", "so happy for you"
            ]
        }
    
    async def analyze(self, profile_data: dict) -> dict:
        """Run comprehensive analysis on profile data"""
        
        # Combine all text content
        all_text = self._combine_text(profile_data)
        
        # Extract posts for analysis (handle both old and new format)
        posts = profile_data.get("posts", [])
        
        # Run linguistic analysis with original vs repost weighting
        linguistic_scores = self._linguistic_analysis(all_text, posts, profile_data.get("post_stats"))
        
        # Get LLM-based analysis and roast
        llm_analysis = await self._llm_analysis(profile_data)
        
        # Combine scores
        return self._combine_analyses(linguistic_scores, llm_analysis)
    
    def _combine_text(self, profile_data: dict) -> str:
        """Combine all text from profile into one string"""
        texts = []
        
        if profile_data.get("about"):
            texts.append(profile_data["about"])
        if profile_data.get("headline"):
            texts.append(profile_data["headline"])
        
        # Handle both old format (list of strings) and new format (list of dicts)
        posts = profile_data.get("posts", [])
        for post in posts:
            if isinstance(post, dict):
                texts.append(post.get("content", ""))
            else:
                texts.append(post)
        
        return "\n\n".join(texts)
    
    def _get_post_content(self, post) -> tuple[str, bool]:
        """Extract content and is_repost from a post (handles both formats)"""
        if isinstance(post, dict):
            return post.get("content", ""), post.get("is_repost", False)
        return post, False  # Old format: assume original
    
    def _linguistic_analysis(self, text: str, posts: list, post_stats: dict = None) -> dict:
        """Perform rule-based linguistic analysis with original vs repost weighting"""
        text_lower = text.lower()
        word_count = len(text.split())
        
        if word_count == 0:
            return self._empty_scores()
        
        # Calculate repost ratio for scoring adjustments
        # Higher ratio of reposts = lower slopmaxxing score (they're not trying as hard)
        # But heavy reposting of cringe content is still cringe
        repost_ratio = 0.0
        if post_stats and post_stats.get("total", 0) > 0:
            repost_ratio = post_stats.get("reposts", 0) / post_stats["total"]
        
        # Weight multiplier: original content is weighted 1.5x more than reposts
        # because it shows more effort in slopmaxxing
        original_weight = 1.5
        repost_weight = 0.6
        
        # Calculate effective weight based on post composition
        if post_stats and post_stats.get("total", 0) > 0:
            original_count = post_stats.get("original", 0)
            repost_count = post_stats.get("reposts", 0)
            total = post_stats["total"]
            content_effort_multiplier = (
                (original_count * original_weight + repost_count * repost_weight) / 
                (total * 1.0)  # Normalized to 1.0 for all original content
            )
        else:
            content_effort_multiplier = 1.0
        
        # AI Detection Score
        ai_score = 0
        ai_matches = []
        
        for phrase in self.ai_markers["filler_phrases"]:
            if phrase in text_lower:
                ai_score += 5
                ai_matches.append(phrase)
        
        for word in self.ai_markers["hedging_words"]:
            count = text_lower.count(word)
            ai_score += count * 3
            if count > 0:
                ai_matches.append(f"{word} (x{count})")
        
        for pattern in self.ai_markers["verbose_patterns"]:
            matches = re.findall(pattern, text_lower)
            ai_score += len(matches) * 4
        
        # Pretentiousness Score
        pretentious_score = 0
        pretentious_matches = []
        
        for buzzword in self.pretentious_markers["buzzwords"]:
            count = text_lower.count(buzzword)
            if count > 0:
                pretentious_score += count * 3
                pretentious_matches.append(f"{buzzword} (x{count})")
        
        for pattern in self.pretentious_markers["humble_brags"]:
            matches = re.findall(pattern, text_lower)
            pretentious_score += len(matches) * 10
        
        for pattern in self.pretentious_markers["anecdotal_patterns"]:
            matches = re.findall(pattern, text_lower)
            pretentious_score += len(matches) * 5
        
        # Slopmaxxing Score
        slop_score = 0
        
        for phrase in self.slop_markers["engagement_bait"]:
            if phrase in text_lower:
                slop_score += 8
        
        emoji_count = len(re.findall(self.slop_markers["emoji_abuse"], text))
        slop_score += min(emoji_count * 2, 30)
        
        hashtag_count = len(re.findall(self.slop_markers["hashtag_spam"], text))
        slop_score += min(hashtag_count * 1.5, 25)
        
        # Congratulation Index
        congrat_score = 0
        for phrase in self.slop_markers["congratulations_spam"]:
            count = text_lower.count(phrase)
            congrat_score += count * 10
        
        # Apply content effort multiplier to slopmaxxing score
        # Original content is weighted more heavily because it shows more "effort" in slopmaxxing
        adjusted_slop_score = slop_score * content_effort_multiplier
        
        # Normalize scores to 0-100
        return {
            "ai_detection": {
                "score": min(ai_score * 2, 100),
                "matches": ai_matches
            },
            "pretentiousness": {
                "score": min(pretentious_score, 100),
                "matches": pretentious_matches
            },
            "slopmaxxing": {
                "score": min(adjusted_slop_score * 1.5, 100),
                "emoji_count": emoji_count,
                "hashtag_count": hashtag_count,
                "original_posts": post_stats.get("original", 0) if post_stats else 0,
                "reposts": post_stats.get("reposts", 0) if post_stats else 0,
                "content_effort_multiplier": round(content_effort_multiplier, 2)
            },
            "congratulation": {
                "score": min(congrat_score, 100)
            }
        }
    
    def _empty_scores(self) -> dict:
        return {
            "ai_detection": {"score": 0, "matches": []},
            "pretentiousness": {"score": 0, "matches": []},
            "slopmaxxing": {"score": 0, "emoji_count": 0, "hashtag_count": 0, "original_posts": 0, "reposts": 0, "content_effort_multiplier": 1.0},
            "congratulation": {"score": 0}
        }
    
    async def _llm_analysis(self, profile_data: dict) -> dict:
        """Use GitHub Models API or Copilot CLI for deeper analysis and roast generation"""
        
        # Check if we have any LLM capability
        if not self.use_api and not self.copilot_path:
            return self._fallback_llm_response()
        
        # Format posts with original/repost indicators
        posts = profile_data.get('posts', [])[:10]
        formatted_posts = []
        for post in posts:
            if isinstance(post, dict):
                content = post.get("content", "")
                is_repost = post.get("is_repost", False)
                prefix = "[REPOST] " if is_repost else "[ORIGINAL] "
                formatted_posts.append(f"- {prefix}{content}")
            else:
                formatted_posts.append(f"- [ORIGINAL] {post}")
        
        # Get post stats
        post_stats = profile_data.get('post_stats', {})
        original_count = post_stats.get('original', 0)
        repost_count = post_stats.get('reposts', 0)
        
        content = f"""
Profile Name: {profile_data.get('name', 'Unknown')}
Headline: {profile_data.get('headline', 'N/A')}

About Section:
{profile_data.get('about', 'N/A')}

Post Statistics:
- Original posts: {original_count}
- Reposts/Shares: {repost_count}

Recent Posts (labeled as ORIGINAL or REPOST):
{chr(10).join(formatted_posts)}
"""

        analysis_prompt = f"""Analyze this LinkedIn profile content and respond ONLY with valid JSON (no markdown, no code blocks).

{content}

Analyze and provide scores for:
1. ai_likelihood (0-100): How likely the content was written by AI (focus on ORIGINAL posts)
2. pretentiousness (0-100): Level of pretentiousness, humble bragging, buzzword abuse
3. truthfulness (0-100): How authentic/truthful the content seems (100 = very truthful)
4. slopmaxxing (0-100): Level of LinkedIn cringe optimization, engagement bait, emoji abuse. Note: Original content shows more "effort" in slopmaxxing than just reposting. Heavy reposters are less committed slopmaxxers.
5. congratulation_index (0-100): How much hollow congratulating they do

Then write a "roast": A sarcastic, comedic roast (3-4 paragraphs) mocking their LinkedIn presence. Be witty and cutting but comedic. Reference specific things from their content. If they have many reposts, mock their lack of original thought.

Respond ONLY with this JSON format, nothing else:
{{"ai_likelihood": {{"score": 50, "reasoning": "..."}}, "pretentiousness": {{"score": 50, "reasoning": "..."}}, "truthfulness": {{"score": 50, "reasoning": "..."}}, "slopmaxxing": {{"score": 50, "reasoning": "..."}}, "congratulation_index": {{"score": 50, "reasoning": "..."}}, "roast": "..."}}"""

        try:
            if self.use_api:
                # Use GitHub Models API
                result = await self._run_github_models_api(analysis_prompt)
            else:
                # Use Copilot CLI
                result = await asyncio.to_thread(
                    self._run_copilot_cli,
                    analysis_prompt
                )
            return result
            
        except Exception as e:
            print(f"LLM analysis error: {e}")
            return self._fallback_llm_response()
    
    async def _run_github_models_api(self, prompt: str) -> dict:
        """Run analysis using GitHub Models API with OpenAI SDK"""
        try:
            from openai import OpenAI
            
            client = OpenAI(
                base_url="https://models.github.ai/inference",
                api_key=self.github_token,
            )
            
            response = await asyncio.to_thread(
                lambda: client.chat.completions.create(
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a sarcastic LinkedIn profile analyzer. You analyze profiles for AI-generated content, pretentiousness, and cringe. Always respond with valid JSON only, no markdown."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    model="openai/gpt-4o-mini",
                    temperature=0.8,
                    max_tokens=2000
                )
            )
            
            output = response.choices[0].message.content
            
            # Try to extract JSON from the output
            json_obj = self._extract_json_object(output)
            if json_obj:
                return json_obj
            else:
                print(f"Could not find valid JSON in API output: {output[:500]}")
                return self._fallback_llm_response()
                
        except ImportError:
            print("OpenAI SDK not installed. Run: pip install openai")
            return self._fallback_llm_response()
        except Exception as e:
            print(f"GitHub Models API error: {e}")
            return self._fallback_llm_response()
    
    def _run_copilot_cli(self, prompt: str) -> dict:
        """Run Copilot CLI and parse the response"""
        try:
            # Call Copilot CLI with the prompt, using gpt-5 model (free with Copilot subscription)
            result = subprocess.run(
                [
                    self.copilot_path,
                    "-p", prompt,
                    "--model", "gpt-5",
                    "--allow-all-tools",
                    "--no-color"
                ],
                capture_output=True,
                text=True,
                timeout=120  # 2 minute timeout
            )
            
            output = result.stdout
            
            # Try to extract JSON from the output
            # Copilot includes extra text like usage stats, so we need to find and parse just the JSON
            json_obj = self._extract_json_object(output)
            if json_obj:
                return json_obj
            else:
                print(f"Could not find valid JSON in Copilot output: {output[:500]}")
                return self._fallback_llm_response()
                
        except subprocess.TimeoutExpired:
            print("Copilot CLI timed out")
            return self._fallback_llm_response()
        except Exception as e:
            print(f"Copilot CLI error: {e}")
            return self._fallback_llm_response()
    
    def _extract_json_object(self, text: str) -> Optional[dict]:
        """Extract a valid JSON object from text that may contain extra content"""
        # Find all potential JSON start positions
        start_positions = [i for i, c in enumerate(text) if c == '{']
        
        for start in start_positions:
            # Try to find matching closing brace by counting
            depth = 0
            in_string = False
            escape_next = False
            
            for i, c in enumerate(text[start:], start):
                if escape_next:
                    escape_next = False
                    continue
                    
                if c == '\\' and in_string:
                    escape_next = True
                    continue
                    
                if c == '"' and not escape_next:
                    in_string = not in_string
                    continue
                
                if not in_string:
                    if c == '{':
                        depth += 1
                    elif c == '}':
                        depth -= 1
                        if depth == 0:
                            # Found complete JSON object
                            json_str = text[start:i+1]
                            try:
                                obj = json.loads(json_str)
                                # Verify it has expected keys
                                if "roast" in obj or "ai_likelihood" in obj:
                                    return obj
                            except json.JSONDecodeError:
                                continue
                            break
        
        return None
    
    def _fallback_llm_response(self) -> dict:
        """Fallback response if LLM fails"""
        return {
            "ai_likelihood": {"score": 50, "reasoning": "Unable to analyze - using default score"},
            "pretentiousness": {"score": 50, "reasoning": "Unable to analyze - using default score"},
            "truthfulness": {"score": 50, "reasoning": "Unable to analyze - using default score"},
            "slopmaxxing": {"score": 50, "reasoning": "Unable to analyze - using default score"},
            "congratulation_index": {"score": 50, "reasoning": "Unable to analyze - using default score"},
            "roast": "We couldn't generate a roast for this profile. They might be too boring even for our AI to mock, which is honestly the most savage burn of all."
        }
    
    def _combine_analyses(self, linguistic: dict, llm: dict) -> dict:
        """Combine linguistic and LLM analyses into final result"""
        
        # Weighted average: 40% linguistic, 60% LLM
        def combine_scores(ling_score: float, llm_data: dict) -> dict:
            llm_score = llm_data.get("score", 50)
            combined = (ling_score * 0.4) + (llm_score * 0.6)
            return {
                "score": round(combined, 1),
                "confidence": 0.8,
                "reasoning": llm_data.get("reasoning", "Analysis based on linguistic patterns and content evaluation")
            }
        
        return {
            "ai_detection": combine_scores(
                linguistic["ai_detection"]["score"],
                llm.get("ai_likelihood", {"score": 50})
            ),
            "pretentiousness": combine_scores(
                linguistic["pretentiousness"]["score"],
                llm.get("pretentiousness", {"score": 50})
            ),
            "truthfulness": {
                "score": 100 - llm.get("truthfulness", {"score": 50}).get("score", 50),  # Invert for "untruthfulness"
                "confidence": 0.7,
                "reasoning": llm.get("truthfulness", {}).get("reasoning", "Based on content analysis")
            },
            "slopmaxxing_level": combine_scores(
                linguistic["slopmaxxing"]["score"],
                llm.get("slopmaxxing", {"score": 50})
            ),
            "congratulation_index": combine_scores(
                linguistic["congratulation"]["score"],
                llm.get("congratulation_index", {"score": 50})
            ),
            "roast": llm.get("roast", "This profile was too unremarkable to roast."),
            "linguistic_details": linguistic
        }

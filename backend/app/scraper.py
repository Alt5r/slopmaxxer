"""
LinkedIn Scraper using linkedin-scraper library with Playwright
Provides real-time scraping of LinkedIn profiles
"""

import asyncio
import os
from pathlib import Path
from typing import Optional

# Session file path
SESSION_DIR = Path(__file__).parent.parent / "sessions"
SESSION_FILE = SESSION_DIR / "linkedin_session.json"


class LinkedInScraperError(Exception):
    """Base exception for LinkedIn scraper errors"""
    pass


class SessionNotFoundError(LinkedInScraperError):
    """Raised when no valid session exists"""
    pass


class LinkedInScraper:
    """
    Scrapes LinkedIn profiles using Playwright.
    Requires an authenticated session to work.
    """
    
    def __init__(self):
        self.session_file = SESSION_FILE
        SESSION_DIR.mkdir(parents=True, exist_ok=True)
    
    def has_session(self) -> bool:
        """Check if a session file exists"""
        return self.session_file.exists()
    
    async def create_session_manual(self) -> bool:
        """
        Create a session by opening browser for manual login.
        Returns True if session was created successfully.
        """
        from playwright.async_api import async_playwright
        
        try:
            async with async_playwright() as p:
                # Launch browser in non-headless mode
                browser = await p.chromium.launch(
                    headless=False,
                    slow_mo=50
                )
                
                context = await browser.new_context(
                    viewport={"width": 1280, "height": 800},
                    user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                )
                
                page = await context.new_page()
                
                # Navigate to LinkedIn login
                await page.goto("https://www.linkedin.com/login")
                
                print("=" * 50)
                print("Please log in to LinkedIn in the browser window...")
                print("You have 5 minutes to complete login.")
                print("=" * 50)
                
                # Wait for successful login by checking for feed or profile elements
                # LinkedIn redirects to /feed/ after successful login
                try:
                    # Wait up to 5 minutes for the user to log in
                    # We check for multiple possible post-login URLs
                    await page.wait_for_url(
                        lambda url: any(x in url for x in ["/feed", "/mynetwork", "/jobs", "/messaging", "/in/"]),
                        timeout=300000  # 5 minutes in milliseconds
                    )
                    
                    print("✓ Login detected!")
                    
                    # Wait a bit for the page to fully load
                    await asyncio.sleep(2)
                    
                    # Save cookies/storage state as session
                    storage_state = await context.storage_state()
                    
                    # Save to file
                    import json
                    with open(self.session_file, 'w') as f:
                        json.dump(storage_state, f, indent=2)
                    
                    print("✓ Session saved successfully!")
                    
                    await browser.close()
                    return True
                    
                except Exception as e:
                    print(f"Login wait failed: {e}")
                    await browser.close()
                    return False
                
        except Exception as e:
            print(f"Failed to create session: {e}")
            return False
    
    async def create_session_credentials(self, email: str, password: str) -> bool:
        """
        Create a session using email/password credentials.
        Returns True if session was created successfully.
        """
        from playwright.async_api import async_playwright
        
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=False, slow_mo=100)
                context = await browser.new_context(
                    viewport={"width": 1280, "height": 800}
                )
                page = await context.new_page()
                
                # Navigate to login page
                await page.goto("https://www.linkedin.com/login")
                await asyncio.sleep(1)
                
                # Fill in credentials
                await page.fill('input[name="session_key"]', email)
                await page.fill('input[name="session_password"]', password)
                
                # Click sign in button
                await page.click('button[type="submit"]')
                
                # Wait for navigation (may need to handle 2FA)
                try:
                    await page.wait_for_url(
                        lambda url: any(x in url for x in ["/feed", "/mynetwork", "/checkpoint"]),
                        timeout=30000
                    )
                    
                    # Check if we hit a checkpoint (2FA, captcha, etc.)
                    if "/checkpoint" in page.url:
                        print("Security checkpoint detected. Please complete verification...")
                        # Wait longer for user to complete verification
                        await page.wait_for_url(
                            lambda url: "/feed" in url or "/mynetwork" in url,
                            timeout=120000
                        )
                    
                    # Save session
                    storage_state = await context.storage_state()
                    import json
                    with open(self.session_file, 'w') as f:
                        json.dump(storage_state, f, indent=2)
                    
                    print("✓ Session saved successfully!")
                    await browser.close()
                    return True
                    
                except Exception as e:
                    print(f"Login failed: {e}")
                    await browser.close()
                    return False
                
        except Exception as e:
            print(f"Failed to create session: {e}")
            return False
    
    async def scrape_profile(self, username: str) -> dict:
        """
        Scrape a LinkedIn profile by username.
        
        Args:
            username: LinkedIn username (the part after /in/)
            
        Returns:
            Dict containing profile data
        """
        if not self.has_session():
            raise SessionNotFoundError(
                "No LinkedIn session found. Please create a session first."
            )
        
        from playwright.async_api import async_playwright
        import json
        
        # Build profile URL
        profile_url = f"https://www.linkedin.com/in/{username}/"
        
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                
                # Load saved session
                with open(self.session_file, 'r') as f:
                    storage_state = json.load(f)
                
                context = await browser.new_context(
                    storage_state=storage_state,
                    viewport={"width": 1280, "height": 800},
                    user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                )
                
                page = await context.new_page()
                
                # Navigate to profile with a more lenient wait
                await page.goto(profile_url, wait_until="domcontentloaded", timeout=60000)
                
                # Wait for the page to be reasonably loaded
                await asyncio.sleep(3)
                
                # Check if we're logged in (not redirected to login page)
                if "/login" in page.url or "/authwall" in page.url:
                    await browser.close()
                    # Delete invalid session
                    if self.session_file.exists():
                        self.session_file.unlink()
                    raise SessionNotFoundError(
                        "LinkedIn session expired. Please create a new session."
                    )
                
                # Check if profile exists
                if "/404" in page.url or await page.query_selector('text="Page not found"'):
                    await browser.close()
                    raise LinkedInScraperError(f"Profile '{username}' not found.")
                
                # Extract profile data
                profile_data = await self._extract_profile_data(page, username)
                
                # Try to get activity posts (now returns list of dicts with is_repost flag)
                activity_posts = await self._scrape_activity(page, username)
                profile_data["posts"].extend(activity_posts)
                
                # Calculate repost stats
                original_count = sum(1 for p in profile_data["posts"] if not p.get("is_repost", False))
                repost_count = sum(1 for p in profile_data["posts"] if p.get("is_repost", False))
                profile_data["post_stats"] = {
                    "total": len(profile_data["posts"]),
                    "original": original_count,
                    "reposts": repost_count
                }
                
                await browser.close()
                return profile_data
                
        except SessionNotFoundError:
            raise
        except LinkedInScraperError:
            raise
        except Exception as e:
            raise LinkedInScraperError(f"Failed to scrape profile: {str(e)}")
    
    async def _extract_profile_data(self, page, username: str) -> dict:
        """Extract profile data from the page"""
        
        # Initialize data structure
        # Posts are now dicts with content and is_repost flag
        data = {
            "username": username,
            "name": None,
            "headline": None,
            "location": None,
            "about": None,
            "experiences": [],
            "educations": [],
            "skills": [],
            "posts": [],
            "post_stats": {"total": 0, "original": 0, "reposts": 0}
        }
        
        try:
            # Extract name
            name_elem = await page.query_selector('h1.text-heading-xlarge')
            if name_elem:
                data["name"] = await name_elem.inner_text()
            
            # Extract headline
            headline_elem = await page.query_selector('div.text-body-medium.break-words')
            if headline_elem:
                data["headline"] = await headline_elem.inner_text()
            
            # Extract location
            location_elem = await page.query_selector('span.text-body-small.inline.t-black--light.break-words')
            if location_elem:
                data["location"] = await location_elem.inner_text()
            
            # Extract about section
            # Click "see more" if present
            see_more = await page.query_selector('section:has(#about) button.inline-show-more-text__button')
            if see_more:
                await see_more.click()
                await asyncio.sleep(0.5)
            
            about_elem = await page.query_selector('section:has(#about) div.inline-show-more-text span[aria-hidden="true"]')
            if about_elem:
                data["about"] = await about_elem.inner_text()
                # About section counts as original content
                data["posts"].append({
                    "content": data["about"],
                    "is_repost": False
                })
            
            # Scroll to load more content
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2)")
            await asyncio.sleep(1)
            
            # Extract experiences
            exp_section = await page.query_selector('section:has(#experience)')
            if exp_section:
                exp_items = await exp_section.query_selector_all('li.artdeco-list__item')
                for item in exp_items[:5]:  # Limit to 5 experiences
                    try:
                        title_elem = await item.query_selector('div.display-flex.align-items-center.mr1 span[aria-hidden="true"]')
                        company_elem = await item.query_selector('span.t-14.t-normal span[aria-hidden="true"]')
                        
                        title = await title_elem.inner_text() if title_elem else None
                        company = await company_elem.inner_text() if company_elem else None
                        
                        if title:
                            exp = {"title": title, "company": company, "description": None}
                            data["experiences"].append(exp)
                    except:
                        continue
            
            # Extract education
            edu_section = await page.query_selector('section:has(#education)')
            if edu_section:
                edu_items = await edu_section.query_selector_all('li.artdeco-list__item')
                for item in edu_items[:3]:  # Limit to 3
                    try:
                        school_elem = await item.query_selector('div.display-flex.align-items-center.mr1 span[aria-hidden="true"]')
                        degree_elem = await item.query_selector('span.t-14.t-normal span[aria-hidden="true"]')
                        
                        school = await school_elem.inner_text() if school_elem else None
                        degree = await degree_elem.inner_text() if degree_elem else None
                        
                        if school:
                            data["educations"].append({"institution": school, "degree": degree})
                    except:
                        continue
            
        except Exception as e:
            print(f"Error extracting profile data: {e}")
        
        return data
    
    async def _scrape_activity(self, page, username: str) -> list[dict]:
        """
        Scrape user's recent posts from activity page.
        Returns a list of post objects with content and is_repost flag.
        """
        posts = []
        seen_texts = set()
        
        try:
            # Navigate to activity page
            activity_url = f"https://www.linkedin.com/in/{username}/recent-activity/all/"
            await page.goto(activity_url, wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(3)
            
            # Scroll to load posts
            for _ in range(3):
                await page.evaluate("window.scrollBy(0, 800)")
                await asyncio.sleep(1)
            
            # Find all feed update items (each post container)
            feed_items = await page.query_selector_all('div.feed-shared-update-v2')
            
            for item in feed_items[:20]:
                try:
                    # Check if this is a repost by looking for repost indicators
                    # LinkedIn shows "reposted" text or has specific data attributes for reposts
                    is_repost = False
                    
                    # Check for repost indicator text (e.g., "John Doe reposted this")
                    header_text = ""
                    header_elem = await item.query_selector('.update-components-actor__sub-description, .update-components-header')
                    if header_elem:
                        header_text = (await header_elem.inner_text()).lower()
                    
                    # Also check for "reposted" link/button
                    repost_indicator = await item.query_selector('[aria-label*="repost"], [data-control-name*="repost"], .update-components-header__text-view')
                    if repost_indicator:
                        indicator_text = (await repost_indicator.inner_text()).lower()
                        header_text += " " + indicator_text
                    
                    # Determine if it's a repost
                    if any(indicator in header_text for indicator in ["reposted", "shared", "repost"]):
                        is_repost = True
                    
                    # Also check data attributes for repost type
                    data_type = await item.get_attribute('data-urn')
                    if data_type and 'reshare' in data_type.lower():
                        is_repost = True
                    
                    # Extract post content
                    content_elem = await item.query_selector('span.break-words.tvm-parent-container')
                    if not content_elem:
                        content_elem = await item.query_selector('[data-test-id="main-feed-activity-card__commentary"]')
                    if not content_elem:
                        content_elem = await item.query_selector('.feed-shared-update-v2__description')
                    
                    if content_elem:
                        text = await content_elem.inner_text()
                        if text and len(text.strip()) > 30:
                            clean_text = text.strip()
                            if clean_text not in seen_texts:
                                seen_texts.add(clean_text)
                                posts.append({
                                    "content": clean_text,
                                    "is_repost": is_repost
                                })
                except Exception as e:
                    print(f"Error extracting post: {e}")
                    continue
            
            # Fallback: try alternative selectors if we didn't get enough posts
            if len(posts) < 5:
                post_elements = await page.query_selector_all('span.break-words.tvm-parent-container')
                for elem in post_elements[:15]:
                    try:
                        text = await elem.inner_text()
                        if text and len(text.strip()) > 30:
                            clean_text = text.strip()
                            if clean_text not in seen_texts:
                                seen_texts.add(clean_text)
                                posts.append({
                                    "content": clean_text,
                                    "is_repost": False  # Can't determine, assume original
                                })
                    except:
                        continue
                        
        except Exception as e:
            print(f"Error scraping activity: {e}")
        
        return posts[:20]
                   
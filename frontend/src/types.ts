export interface AnalysisScore {
  score: number;
  confidence: number;
  reasoning: string;
}

export interface PostStats {
  total: number;
  original: number;
  reposts: number;
}

export interface SlopmaxxingScore extends AnalysisScore {
  emoji_count?: number;
  hashtag_count?: number;
  original_posts?: number;
  reposts?: number;
  content_effort_multiplier?: number;
}

export interface AnalysisResult {
  username: string;
  profile_name: string | null;
  about_section: string | null;
  posts: string[];
  post_stats?: PostStats;
  ai_detection: AnalysisScore;
  pretentiousness: AnalysisScore;
  truthfulness: AnalysisScore;
  slopmaxxing_level: SlopmaxxingScore;
  congratulation_index: AnalysisScore;
  overall_score: number;
  roast: string;
  raw_analysis: Record<string, unknown>;
}

export interface LeaderboardEntry {
  username: string;
  profile_name: string | null;
  overall_score: number;
  ai_detection: number;
  pretentiousness: number;
  slopmaxxing_level: number;
  analyzed_at: string;
}

export interface Message {
  id: string;
  type: 'user' | 'assistant' | 'loading';
  content: string;
  analysis?: AnalysisResult;
  timestamp: Date;
}

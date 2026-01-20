import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Loader2, Brain, Award, Heart, Flame, LogIn, LogOut, 
  TrendingUp, AlertCircle, Sparkles, Zap, Target, Coffee,
  ArrowRight, ExternalLink, Trophy
} from 'lucide-react';
import { AnalysisResult } from './types';
import { analyzeProfile, getSessionStatus, createSession, deleteSession } from './api';
import Leaderboard from './Leaderboard';

function App() {
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [hasSession, setHasSession] = useState<boolean | null>(null);
  const [isCreatingSession, setIsCreatingSession] = useState(false);
  const [analysis, setAnalysis] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [showLeaderboard, setShowLeaderboard] = useState(false);

  useEffect(() => {
    checkSession();
  }, []);

  const checkSession = async () => {
    try {
      const status = await getSessionStatus();
      setHasSession(status.has_session);
    } catch {
      setHasSession(false);
      setError("Backend not connected. Make sure the server is running on port 8000.");
    }
  };

  const handleCreateSession = async () => {
    setIsCreatingSession(true);
    setStatusMessage("Opening browser for LinkedIn login...");
    setError(null);

    try {
      const result = await createSession();
      if (result.success) {
        setHasSession(true);
        setStatusMessage("Session created successfully!");
        setTimeout(() => setStatusMessage(null), 3000);
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Unknown error';
      setError(`Failed to create session: ${errorMessage}`);
      setStatusMessage(null);
    } finally {
      setIsCreatingSession(false);
    }
  };

  const handleDeleteSession = async () => {
    try {
      await deleteSession();
      setHasSession(false);
      setAnalysis(null);
      setStatusMessage("Logged out successfully");
      setTimeout(() => setStatusMessage(null), 3000);
    } catch (err) {
      console.error('Failed to delete session:', err);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const username = input.trim()
      .replace(/.*linkedin\.com\/in\//, '')
      .replace(/\/$/, '')
      .replace(/\?.*$/, '');
    
    setIsLoading(true);
    setError(null);
    setAnalysis(null);

    try {
      const result = await analyzeProfile(username);
      setAnalysis(result);
      setInput('');
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Unknown error occurred';
      setError(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  // Show leaderboard if selected
  if (showLeaderboard) {
    return <Leaderboard onBack={() => setShowLeaderboard(false)} />;
  }

  return (
    <div className="min-h-screen bg-[#0a0a0a] text-white p-4 md:p-6 lg:p-8">
      <div className="max-w-7xl mx-auto">
        
        {/* Bento Grid Layout */}
        <div className="grid grid-cols-12 gap-4 auto-rows-[minmax(80px,auto)]">
          
          {/* Header Card - Title */}
          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="col-span-12 md:col-span-8 row-span-2 bg-gradient-to-br from-[#1a1a1a] to-[#0f0f0f] rounded-3xl p-8 border border-white/5 relative overflow-hidden group"
          >
            <div className="absolute inset-0 bg-gradient-to-br from-orange-500/10 via-transparent to-red-500/10 opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
            <div className="relative z-10">
              <div className="flex items-center gap-3 mb-4">
                <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-orange-500 to-red-600 flex items-center justify-center shadow-lg shadow-orange-500/25">
                  <Flame className="w-8 h-8 text-white" />
                </div>
                <div className="flex-1">
                  <h1 className="text-4xl md:text-5xl font-black tracking-tight">SLOPMAXXER</h1>
                  <p className="text-white/40 text-sm tracking-widest uppercase">LinkedIn Cringe Detector</p>
                </div>
                <button
                  onClick={() => setShowLeaderboard(true)}
                  className="flex items-center gap-2 px-4 py-2 rounded-xl bg-gradient-to-r from-yellow-500/20 to-orange-500/20 hover:from-yellow-500/30 hover:to-orange-500/30 text-yellow-400 hover:text-yellow-300 transition-all border border-yellow-500/20"
                >
                  <Trophy className="w-5 h-5" />
                  <span className="hidden md:inline">Leaderboard</span>
                </button>
              </div>
              <p className="text-white/60 text-lg max-w-xl leading-relaxed mt-6">
                Analyze LinkedIn profiles for <span className="text-orange-400 font-semibold">AI-generated content</span>, 
                pretentiousness, and peak <span className="text-red-400 font-semibold">slopmaxxing behavior</span>. 
                Get a brutally honest roast.
              </p>
            </div>
            <div className="absolute -bottom-10 -right-10 w-40 h-40 bg-gradient-to-br from-orange-500/20 to-red-500/20 rounded-full blur-3xl" />
          </motion.div>

          {/* Session Status Card */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="col-span-12 md:col-span-4 row-span-2 bg-[#1a1a1a] rounded-3xl p-6 border border-white/5 flex flex-col justify-between"
          >
            <div>
              <div className="flex items-center gap-2 mb-4">
                <div className={`w-3 h-3 rounded-full ${hasSession ? 'bg-green-500 animate-pulse' : 'bg-yellow-500'}`} />
                <span className="text-white/60 text-sm uppercase tracking-wider">Status</span>
              </div>
              <h2 className="text-2xl font-bold mb-2">
                {hasSession === null ? 'Checking...' : hasSession ? 'Connected' : 'Not Connected'}
              </h2>
              <p className="text-white/40 text-sm">
                {hasSession ? 'Ready to analyze LinkedIn profiles' : 'Login to LinkedIn to start analyzing'}
              </p>
            </div>
            
            {hasSession ? (
              <button
                onClick={handleDeleteSession}
                className="mt-4 flex items-center justify-center gap-2 w-full py-3 px-4 rounded-xl bg-white/5 hover:bg-white/10 text-white/70 hover:text-white transition-all border border-white/10"
              >
                <LogOut className="w-5 h-5" />
                Disconnect
              </button>
            ) : (
              <button
                onClick={handleCreateSession}
                disabled={isCreatingSession}
                className="mt-4 flex items-center justify-center gap-2 w-full py-3 px-4 rounded-xl bg-gradient-to-r from-blue-500 to-blue-600 hover:from-blue-600 hover:to-blue-700 text-white font-medium transition-all disabled:opacity-50 shadow-lg shadow-blue-500/25"
              >
                {isCreatingSession ? (
                  <Loader2 className="w-5 h-5 animate-spin" />
                ) : (
                  <LogIn className="w-5 h-5" />
                )}
                {isCreatingSession ? 'Opening Browser...' : 'Login to LinkedIn'}
              </button>
            )}
          </motion.div>

          {/* Search Input Card */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="col-span-12 row-span-1 bg-[#1a1a1a] rounded-3xl p-4 border border-white/5"
          >
            <form onSubmit={handleSubmit} className="flex gap-3">
              <div className="flex-1 relative">
                <input
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  placeholder={hasSession ? "Enter LinkedIn username or profile URL..." : "Login first to analyze profiles..."}
                  className="w-full bg-white/5 border border-white/10 rounded-2xl px-5 py-4 text-white placeholder-white/30 focus:outline-none focus:border-orange-500/50 focus:ring-2 focus:ring-orange-500/20 transition-all disabled:opacity-50 text-lg"
                  disabled={isLoading || !hasSession}
                />
              </div>
              <button
                type="submit"
                disabled={!input.trim() || isLoading || !hasSession}
                className="px-8 py-4 rounded-2xl bg-gradient-to-r from-orange-500 to-red-500 text-white font-bold disabled:opacity-50 disabled:cursor-not-allowed hover:from-orange-600 hover:to-red-600 transition-all flex items-center gap-2 shadow-lg shadow-orange-500/25"
              >
                {isLoading ? (
                  <>
                    <Loader2 className="w-5 h-5 animate-spin" />
                    Analyzing...
                  </>
                ) : (
                  <>
                    <Zap className="w-5 h-5" />
                    Analyze
                  </>
                )}
              </button>
            </form>
          </motion.div>

          {/* Status/Error Messages */}
          <AnimatePresence>
            {(statusMessage || error) && (
              <motion.div
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                className={`col-span-12 rounded-2xl p-4 ${
                  error 
                    ? 'bg-red-500/10 border border-red-500/20 text-red-400' 
                    : 'bg-green-500/10 border border-green-500/20 text-green-400'
                }`}
              >
                {error || statusMessage}
              </motion.div>
            )}
          </AnimatePresence>

          {/* Loading State */}
          <AnimatePresence>
            {isLoading && (
              <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.95 }}
                className="col-span-12 row-span-3 bg-[#1a1a1a] rounded-3xl p-8 border border-white/5 flex flex-col items-center justify-center"
              >
                <div className="relative">
                  <div className="w-20 h-20 rounded-full border-4 border-white/10 border-t-orange-500 animate-spin" />
                  <Flame className="w-8 h-8 text-orange-500 absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2" />
                </div>
                <p className="text-white/60 mt-6 text-lg">Scraping profile & detecting cringe...</p>
                <p className="text-white/30 text-sm mt-2">This may take a moment</p>
              </motion.div>
            )}
          </AnimatePresence>

          {/* Analysis Results */}
          <AnimatePresence>
            {analysis && !isLoading && (
              <>
                {/* Profile Card */}
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="col-span-12 md:col-span-4 row-span-2 bg-gradient-to-br from-[#1a1a1a] to-[#0f0f0f] rounded-3xl p-6 border border-white/5 relative overflow-hidden"
                >
                  <div className="absolute top-0 right-0 w-32 h-32 bg-gradient-to-br from-blue-500/20 to-purple-500/20 rounded-full blur-3xl" />
                  <div className="relative z-10">
                    <div className="w-20 h-20 rounded-2xl bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center text-3xl font-bold mb-4 shadow-lg shadow-blue-500/25">
                      {analysis.profile_name?.[0]?.toUpperCase() || analysis.username[0].toUpperCase()}
                    </div>
                    <h3 className="text-2xl font-bold mb-1">{analysis.profile_name || `@${analysis.username}`}</h3>
                    <p className="text-white/40">@{analysis.username}</p>
                    <a 
                      href={`https://linkedin.com/in/${analysis.username}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-2 mt-4 text-blue-400 hover:text-blue-300 transition-colors text-sm"
                    >
                      View Profile <ExternalLink className="w-4 h-4" />
                    </a>
                  </div>
                </motion.div>

                {/* Overall Cringe Score - Large */}
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.1 }}
                  className="col-span-12 md:col-span-4 row-span-2 bg-gradient-to-br from-orange-500/20 via-red-500/10 to-[#1a1a1a] rounded-3xl p-6 border border-orange-500/20 flex flex-col items-center justify-center relative overflow-hidden"
                >
                  <div className="absolute inset-0 bg-[radial-gradient(circle_at_center,_var(--tw-gradient-stops))] from-orange-500/10 via-transparent to-transparent" />
                  <div className="relative z-10 text-center">
                    <Sparkles className="w-8 h-8 text-orange-400 mx-auto mb-2" />
                    <p className="text-white/60 text-sm uppercase tracking-wider mb-2">Overall Slop Score</p>
                    <div className="text-7xl font-black bg-gradient-to-r from-orange-400 to-red-500 bg-clip-text text-transparent">
                      {Math.round(analysis.overall_score)}
                    </div>
                    <p className="text-white/40 text-sm mt-1">/100</p>
                    <p className="text-white/30 text-xs mt-2">Added to leaderboard! 🏆</p>
                  </div>
                </motion.div>

                {/* Individual Score Cards */}
                <ScoreCardBento
                  label="AI Content"
                  score={analysis.ai_detection.score}
                  icon={<Brain className="w-6 h-6" />}
                  color="purple"
                  delay={0.2}
                />
                <ScoreCardBento
                  label="Pretentiousness"
                  score={analysis.pretentiousness.score}
                  icon={<Award className="w-6 h-6" />}
                  color="yellow"
                  delay={0.25}
                />
                <ScoreCardBento
                  label="BS Meter"
                  score={analysis.truthfulness.score}
                  icon={<AlertCircle className="w-6 h-6" />}
                  color="red"
                  delay={0.3}
                />
                <ScoreCardBento
                  label="Slopmaxxing"
                  score={analysis.slopmaxxing_level.score}
                  icon={<TrendingUp className="w-6 h-6" />}
                  color="orange"
                  delay={0.35}
                />
                <ScoreCardBento
                  label="Congrats Index"
                  score={analysis.congratulation_index.score}
                  icon={<Heart className="w-6 h-6" />}
                  color="pink"
                  delay={0.4}
                />
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.45 }}
                  className="col-span-6 md:col-span-2 row-span-2 bg-[#1a1a1a] rounded-3xl p-4 border border-white/5 flex flex-col items-center justify-center"
                >
                  <Target className="w-8 h-8 text-white/20 mb-2" />
                  <p className="text-white/40 text-xs text-center">Analyzed with AI</p>
                </motion.div>

                {/* Roast Card - Full Width */}
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.5 }}
                  className="col-span-12 row-span-3 bg-gradient-to-br from-[#1a1a1a] via-[#1a1a1a] to-orange-500/5 rounded-3xl p-8 border border-white/5 relative overflow-hidden"
                >
                  <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-orange-500 via-red-500 to-pink-500" />
                  <div className="flex items-center gap-3 mb-6">
                    <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-orange-500 to-red-600 flex items-center justify-center">
                      <Flame className="w-6 h-6 text-white" />
                    </div>
                    <div>
                      <h3 className="text-2xl font-bold">The Roast</h3>
                      <p className="text-white/40 text-sm">Brutally honest analysis</p>
                    </div>
                  </div>
                  <div className="text-white/80 text-lg leading-relaxed whitespace-pre-wrap">
                    {analysis.roast}
                  </div>
                </motion.div>

                {/* Reasoning Card */}
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.6 }}
                  className="col-span-12 md:col-span-6 row-span-2 bg-[#1a1a1a] rounded-3xl p-6 border border-white/5"
                >
                  <h4 className="text-lg font-bold mb-4 flex items-center gap-2">
                    <Coffee className="w-5 h-5 text-white/40" />
                    Detailed Reasoning
                  </h4>
                  <div className="space-y-4 max-h-64 overflow-y-auto pr-2">
                    <ReasoningItem label="AI Detection" reasoning={analysis.ai_detection.reasoning} color="purple" />
                    <ReasoningItem label="Pretentiousness" reasoning={analysis.pretentiousness.reasoning} color="yellow" />
                    <ReasoningItem label="BS Meter" reasoning={analysis.truthfulness.reasoning} color="red" />
                    <ReasoningItem label="Slopmaxxing" reasoning={analysis.slopmaxxing_level.reasoning} color="orange" />
                    <ReasoningItem label="Congrats Index" reasoning={analysis.congratulation_index.reasoning} color="pink" />
                  </div>
                </motion.div>

                {/* Scraped Content Card */}
                {analysis.posts.length > 0 && (
                  <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.7 }}
                    className="col-span-12 md:col-span-6 row-span-2 bg-[#1a1a1a] rounded-3xl p-6 border border-white/5"
                  >
                    <h4 className="text-lg font-bold mb-2">
                      Scraped Content ({analysis.posts.length})
                    </h4>
                    {/* Post Stats */}
                    {analysis.post_stats && (
                      <div className="flex gap-4 mb-4 text-xs">
                        <span className="bg-green-500/20 text-green-400 px-2 py-1 rounded-full">
                          ✍️ Original: {analysis.post_stats.original}
                        </span>
                        <span className="bg-blue-500/20 text-blue-400 px-2 py-1 rounded-full">
                          🔄 Reposts: {analysis.post_stats.reposts}
                        </span>
                        {analysis.slopmaxxing_level.content_effort_multiplier !== undefined && (
                          <span className="bg-orange-500/20 text-orange-400 px-2 py-1 rounded-full">
                            📊 Effort: {(analysis.slopmaxxing_level.content_effort_multiplier * 100).toFixed(0)}%
                          </span>
                        )}
                      </div>
                    )}
                    <div className="space-y-3 max-h-64 overflow-y-auto pr-2">
                      {analysis.posts.slice(0, 5).map((post, i) => (
                        <div key={i} className="bg-white/5 rounded-xl p-3 text-sm text-white/60">
                          {post.slice(0, 200)}{post.length > 200 ? '...' : ''}
                        </div>
                      ))}
                    </div>
                  </motion.div>
                )}
              </>
            )}
          </AnimatePresence>

          {/* Empty State / Feature Cards */}
          {!analysis && !isLoading && (
            <>
              <FeatureCard
                icon={<Brain className="w-8 h-8" />}
                title="AI Detection"
                description="Detects ChatGPT-style content"
                color="purple"
                delay={0.3}
              />
              <FeatureCard
                icon={<Award className="w-8 h-8" />}
                title="Pretentiousness"
                description="Measures humble-bragging levels"
                color="yellow"
                delay={0.4}
              />
              <FeatureCard
                icon={<TrendingUp className="w-8 h-8" />}
                title="Slopmaxxing"
                description="LinkedIn cringe optimization"
                color="orange"
                delay={0.5}
              />
              <FeatureCard
                icon={<Heart className="w-8 h-8" />}
                title="Congrats Index"
                description="Hollow congratulation score"
                color="pink"
                delay={0.6}
              />
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.7 }}
                className="col-span-12 md:col-span-8 row-span-2 bg-[#1a1a1a] rounded-3xl p-8 border border-white/5 flex items-center justify-center"
              >
                <div className="text-center">
                  <div className="w-16 h-16 rounded-full bg-white/5 flex items-center justify-center mx-auto mb-4">
                    <ArrowRight className="w-8 h-8 text-white/20" />
                  </div>
                  <p className="text-white/40 text-lg">Enter a LinkedIn username above to get started</p>
                  <p className="text-white/20 text-sm mt-2">Example: johndoe or https://linkedin.com/in/johndoe</p>
                </div>
              </motion.div>
            </>
          )}

          {/* Footer */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.8 }}
            className="col-span-12 py-6 text-center text-white/20 text-sm"
          >
            <p>Built with 🔥 for detecting LinkedIn cringe</p>
          </motion.div>

        </div>
      </div>
    </div>
  );
}

function ScoreCardBento({ 
  label, 
  score, 
  icon,
  color,
  delay
}: { 
  label: string; 
  score: number; 
  icon: React.ReactNode;
  color: 'purple' | 'yellow' | 'red' | 'orange' | 'pink';
  delay: number;
}) {
  const getGradient = () => {
    const gradients = {
      purple: 'from-purple-500/20 to-purple-900/10 border-purple-500/20',
      yellow: 'from-yellow-500/20 to-yellow-900/10 border-yellow-500/20',
      red: 'from-red-500/20 to-red-900/10 border-red-500/20',
      orange: 'from-orange-500/20 to-orange-900/10 border-orange-500/20',
      pink: 'from-pink-500/20 to-pink-900/10 border-pink-500/20',
    };
    return gradients[color];
  };

  const getIconColor = () => {
    const colors = {
      purple: 'text-purple-400',
      yellow: 'text-yellow-400',
      red: 'text-red-400',
      orange: 'text-orange-400',
      pink: 'text-pink-400',
    };
    return colors[color];
  };

  const getScoreColor = () => {
    if (score < 30) return 'text-green-400';
    if (score < 60) return 'text-yellow-400';
    return 'text-red-400';
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay }}
      className={`col-span-6 md:col-span-2 row-span-2 bg-gradient-to-br ${getGradient()} rounded-3xl p-4 border flex flex-col justify-between`}
    >
      <div className={`${getIconColor()} mb-2`}>{icon}</div>
      <div>
        <p className="text-white/50 text-xs uppercase tracking-wider mb-1">{label}</p>
        <div className="flex items-baseline gap-1">
          <span className={`text-3xl font-black ${getScoreColor()}`}>{Math.round(score)}</span>
          <span className="text-white/30 text-sm">/100</span>
        </div>
        <div className="mt-2 h-1 bg-black/30 rounded-full overflow-hidden">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${score}%` }}
            transition={{ duration: 0.8, ease: 'easeOut', delay: delay + 0.2 }}
            className={`h-full rounded-full ${
              score < 30 ? 'bg-green-500' : score < 60 ? 'bg-yellow-500' : 'bg-red-500'
            }`}
          />
        </div>
      </div>
    </motion.div>
  );
}

function FeatureCard({
  icon,
  title,
  description,
  color,
  delay
}: {
  icon: React.ReactNode;
  title: string;
  description: string;
  color: 'purple' | 'yellow' | 'orange' | 'pink';
  delay: number;
}) {
  const getBg = () => {
    const bgs = {
      purple: 'hover:bg-purple-500/10 hover:border-purple-500/20',
      yellow: 'hover:bg-yellow-500/10 hover:border-yellow-500/20',
      orange: 'hover:bg-orange-500/10 hover:border-orange-500/20',
      pink: 'hover:bg-pink-500/10 hover:border-pink-500/20',
    };
    return bgs[color];
  };

  const getIconColor = () => {
    const colors = {
      purple: 'text-purple-400 group-hover:text-purple-300',
      yellow: 'text-yellow-400 group-hover:text-yellow-300',
      orange: 'text-orange-400 group-hover:text-orange-300',
      pink: 'text-pink-400 group-hover:text-pink-300',
    };
    return colors[color];
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay }}
      className={`col-span-6 md:col-span-3 row-span-2 bg-[#1a1a1a] rounded-3xl p-6 border border-white/5 transition-all duration-300 group cursor-default ${getBg()}`}
    >
      <div className={`${getIconColor()} mb-4 transition-colors`}>{icon}</div>
      <h3 className="text-lg font-bold mb-1">{title}</h3>
      <p className="text-white/40 text-sm">{description}</p>
    </motion.div>
  );
}

function ReasoningItem({ label, reasoning, color }: { label: string; reasoning: string; color: string }) {
  const getBorderColor = () => {
    const colors: Record<string, string> = {
      purple: 'border-purple-500/50',
      yellow: 'border-yellow-500/50',
      red: 'border-red-500/50',
      orange: 'border-orange-500/50',
      pink: 'border-pink-500/50',
    };
    return colors[color] || 'border-white/20';
  };

  return (
    <div className={`border-l-2 ${getBorderColor()} pl-3`}>
      <h5 className="text-white/60 text-sm font-medium mb-1">{label}</h5>
      <p className="text-white/40 text-sm">{reasoning}</p>
    </div>
  );
}

export default App;

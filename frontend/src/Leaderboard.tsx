import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  Trophy, Flame, Crown, Medal, ArrowLeft, Brain, Award, TrendingUp,
  ExternalLink, RefreshCw, Loader2
} from 'lucide-react';
import { LeaderboardEntry } from './types';
import { getLeaderboard } from './api';

interface LeaderboardProps {
  onBack: () => void;
}

export default function Leaderboard({ onBack }: LeaderboardProps) {
  const [entries, setEntries] = useState<LeaderboardEntry[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchLeaderboard();
  }, []);

  const fetchLeaderboard = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await getLeaderboard();
      setEntries(data);
    } catch (err) {
      setError('Failed to load leaderboard');
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  const getRankIcon = (rank: number) => {
    switch (rank) {
      case 1:
        return <Crown className="w-6 h-6 text-yellow-400" />;
      case 2:
        return <Medal className="w-6 h-6 text-gray-300" />;
      case 3:
        return <Medal className="w-6 h-6 text-amber-600" />;
      default:
        return <span className="text-white/40 font-mono text-lg">#{rank}</span>;
    }
  };

  const getRankBg = (rank: number) => {
    switch (rank) {
      case 1:
        return 'bg-gradient-to-r from-yellow-500/20 via-yellow-500/10 to-transparent border-yellow-500/30';
      case 2:
        return 'bg-gradient-to-r from-gray-400/20 via-gray-400/10 to-transparent border-gray-400/30';
      case 3:
        return 'bg-gradient-to-r from-amber-600/20 via-amber-600/10 to-transparent border-amber-600/30';
      default:
        return 'bg-[#1a1a1a] border-white/5';
    }
  };

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', { 
      month: 'short', 
      day: 'numeric',
      year: 'numeric'
    });
  };

  return (
    <div className="min-h-screen bg-[#0a0a0a] text-white p-4 md:p-6 lg:p-8">
      <div className="max-w-5xl mx-auto">
        
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <button
            onClick={onBack}
            className="flex items-center gap-2 text-white/60 hover:text-white transition-colors mb-6"
          >
            <ArrowLeft className="w-5 h-5" />
            Back to Analyzer
          </button>
          
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-yellow-500 to-orange-600 flex items-center justify-center shadow-lg shadow-yellow-500/25">
                <Trophy className="w-9 h-9 text-white" />
              </div>
              <div>
                <h1 className="text-4xl md:text-5xl font-black tracking-tight">LEADERBOARD</h1>
                <p className="text-white/40 text-sm tracking-widest uppercase mt-1">Hall of LinkedIn Shame</p>
              </div>
            </div>
            
            <button
              onClick={fetchLeaderboard}
              disabled={isLoading}
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-white/5 hover:bg-white/10 text-white/60 hover:text-white transition-all border border-white/10"
            >
              <RefreshCw className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`} />
              Refresh
            </button>
          </div>
        </motion.div>

        {/* Stats Bar */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="grid grid-cols-3 gap-4 mb-8"
        >
          <div className="bg-[#1a1a1a] rounded-2xl p-4 border border-white/5 text-center">
            <p className="text-3xl font-black text-white">{entries.length}</p>
            <p className="text-white/40 text-sm">Total Analyzed</p>
          </div>
          <div className="bg-[#1a1a1a] rounded-2xl p-4 border border-white/5 text-center">
            <p className="text-3xl font-black text-orange-400">
              {entries.length > 0 ? Math.round(entries[0]?.overall_score || 0) : 0}
            </p>
            <p className="text-white/40 text-sm">Top Score</p>
          </div>
          <div className="bg-[#1a1a1a] rounded-2xl p-4 border border-white/5 text-center">
            <p className="text-3xl font-black text-white/60">
              {entries.length > 0 ? Math.round(entries.reduce((a, b) => a + b.overall_score, 0) / entries.length) : 0}
            </p>
            <p className="text-white/40 text-sm">Average Score</p>
          </div>
        </motion.div>

        {/* Loading State */}
        {isLoading && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="flex flex-col items-center justify-center py-20"
          >
            <Loader2 className="w-12 h-12 text-orange-500 animate-spin mb-4" />
            <p className="text-white/40">Loading leaderboard...</p>
          </motion.div>
        )}

        {/* Error State */}
        {error && !isLoading && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="bg-red-500/10 border border-red-500/20 rounded-2xl p-6 text-center"
          >
            <p className="text-red-400">{error}</p>
          </motion.div>
        )}

        {/* Empty State */}
        {!isLoading && !error && entries.length === 0 && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="bg-[#1a1a1a] rounded-3xl p-12 border border-white/5 text-center"
          >
            <div className="w-20 h-20 rounded-full bg-white/5 flex items-center justify-center mx-auto mb-6">
              <Flame className="w-10 h-10 text-white/20" />
            </div>
            <h3 className="text-2xl font-bold mb-2">No Slopmaxxers Yet</h3>
            <p className="text-white/40 max-w-md mx-auto">
              The leaderboard is empty. Go analyze some LinkedIn profiles to start building the hall of shame!
            </p>
          </motion.div>
        )}

        {/* Leaderboard Table */}
        {!isLoading && !error && entries.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="space-y-3"
          >
            {/* Table Header */}
            <div className="grid grid-cols-12 gap-4 px-6 py-3 text-white/40 text-sm uppercase tracking-wider">
              <div className="col-span-1">Rank</div>
              <div className="col-span-4">Profile</div>
              <div className="col-span-2 text-center">Overall</div>
              <div className="col-span-1 text-center hidden md:block" aria-label="AI Detection">
                <Brain className="w-4 h-4 mx-auto" />
              </div>
              <div className="col-span-1 text-center hidden md:block" aria-label="Pretentiousness">
                <Award className="w-4 h-4 mx-auto" />
              </div>
              <div className="col-span-1 text-center hidden md:block" aria-label="Slopmaxxing">
                <TrendingUp className="w-4 h-4 mx-auto" />
              </div>
              <div className="col-span-2 text-right hidden md:block">Analyzed</div>
            </div>

            {/* Entries */}
            {entries.map((entry, index) => (
              <motion.div
                key={entry.username}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.1 + index * 0.03 }}
                className={`grid grid-cols-12 gap-4 px-6 py-4 rounded-2xl border ${getRankBg(index + 1)} items-center group hover:scale-[1.01] transition-transform`}
              >
                {/* Rank */}
                <div className="col-span-1 flex items-center justify-center">
                  {getRankIcon(index + 1)}
                </div>

                {/* Profile */}
                <div className="col-span-4 flex items-center gap-3">
                  <div className={`w-12 h-12 rounded-xl flex items-center justify-center text-lg font-bold ${
                    index === 0 ? 'bg-gradient-to-br from-yellow-500 to-orange-500' :
                    index === 1 ? 'bg-gradient-to-br from-gray-400 to-gray-500' :
                    index === 2 ? 'bg-gradient-to-br from-amber-600 to-amber-700' :
                    'bg-gradient-to-br from-purple-500 to-blue-500'
                  }`}>
                    {entry.profile_name?.[0]?.toUpperCase() || entry.username[0].toUpperCase()}
                  </div>
                  <div>
                    <p className="font-semibold text-white group-hover:text-orange-400 transition-colors">
                      {entry.profile_name || `@${entry.username}`}
                    </p>
                    <a 
                      href={`https://linkedin.com/in/${entry.username}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-white/40 text-sm hover:text-blue-400 transition-colors flex items-center gap-1"
                    >
                      @{entry.username}
                      <ExternalLink className="w-3 h-3" />
                    </a>
                  </div>
                </div>

                {/* Overall Score */}
                <div className="col-span-2 text-center">
                  <span className={`text-3xl font-black ${
                    entry.overall_score >= 70 ? 'text-red-400' :
                    entry.overall_score >= 40 ? 'text-yellow-400' :
                    'text-green-400'
                  }`}>
                    {Math.round(entry.overall_score)}
                  </span>
                  <span className="text-white/30 text-sm">/100</span>
                </div>

                {/* Individual Scores - Hidden on mobile */}
                <div className="col-span-1 text-center hidden md:block">
                  <span className="text-purple-400 font-semibold">{Math.round(entry.ai_detection)}</span>
                </div>
                <div className="col-span-1 text-center hidden md:block">
                  <span className="text-yellow-400 font-semibold">{Math.round(entry.pretentiousness)}</span>
                </div>
                <div className="col-span-1 text-center hidden md:block">
                  <span className="text-orange-400 font-semibold">{Math.round(entry.slopmaxxing_level)}</span>
                </div>

                {/* Date */}
                <div className="col-span-2 text-right text-white/40 text-sm hidden md:block">
                  {formatDate(entry.analyzed_at)}
                </div>
              </motion.div>
            ))}
          </motion.div>
        )}

        {/* Footer */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
          className="py-8 text-center text-white/20 text-sm"
        >
          <p>🏆 May the cringiest profile win</p>
        </motion.div>
      </div>
    </div>
  );
}

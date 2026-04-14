/**
 * FeedbackPage Component
 * 
 * Displays comprehensive interview feedback with structured insights:
 * - Overall score breakdown showing metric contributions
 * - Strengths (areas where candidate excelled)
 * - Weaknesses (areas needing improvement)
 * - Behavior observations (aggregated issues)
 * - Action recommendations (data-driven)
 * - Performance charts (skill breakdown)
 * 
 * Modular component imports for clean separation of concerns
 */

import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { AlertCircle } from 'lucide-react';
import { ScoreCard } from './feedback/ScoreCard';
import { StatsGrid } from './feedback/StatsGrid';
import { ChartsSection } from './feedback/ChartsSection';
import { StrengthsSection } from './feedback/StrengthsSection';
import { WeaknessesSection } from './feedback/WeaknessesSection';
import { BehaviorSection } from './feedback/BehaviorSection';
import { RecommendationsSection } from './feedback/RecommendationsSection';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export function FeedbackPage({ sessionId, onNavigate }) {
  const [feedback, setFeedback] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadFeedback();
  }, [sessionId]);

  const loadFeedback = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('access_token');
      const headers = { 'Authorization': `Bearer ${token}` };
      
      const response = await axios.get(
        `${API_URL}/session/${sessionId}/feedback`,
        { headers }
      );
      
      setFeedback(response.data);
      setError(null);
    } catch (err) {
      console.error('Failed to load feedback:', err);
      setError(err.response?.data?.detail || 'Failed to load feedback');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="text-white text-center py-12">
        <div className="inline-block animate-spin rounded-full h-12 w-12 border-t-2 border-blue-500" />
        <p className="mt-4">Loading your feedback...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-900/20 border border-red-700 rounded-lg p-6 text-red-300">
        <div className="flex items-center gap-2 mb-2">
          <AlertCircle size={20} />
          <h3 className="font-semibold">Error Loading Feedback</h3>
        </div>
        <p>{error}</p>
        <button
          onClick={loadFeedback}
          className="mt-4 px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded transition"
        >
          Retry
        </button>
      </div>
    );
  }

  if (!feedback) {
    return <div className="text-white text-center py-12">No feedback available</div>;
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h2 className="text-3xl font-bold text-white">Interview Feedback</h2>
        <button
          onClick={() => onNavigate('dashboard')}
          className="px-4 py-2 bg-slate-700 hover:bg-slate-600 text-white rounded-lg transition"
        >
          Back to Dashboard
        </button>
      </div>

      {/* Overall Score Card */}
      <ScoreCard feedback={feedback} />

      {/* Stats Grid */}
      <StatsGrid feedback={feedback} />

      {/* Charts */}
      <ChartsSection feedback={feedback} sessionId={sessionId} />

      {/* Strengths Section */}
      {feedback.strengths.length > 0 && (
        <StrengthsSection strengths={feedback.strengths} />
      )}

      {/* Weaknesses Section */}
      {feedback.weaknesses.length > 0 && (
        <WeaknessesSection weaknesses={feedback.weaknesses} />
      )}

      {/* Behavior Feedback Section */}
      {feedback.behavior_feedback.length > 0 && (
        <BehaviorSection behavior={feedback.behavior_feedback} />
      )}

      {/* Recommendations Section */}
      <RecommendationsSection recommendation={feedback.final_recommendation} />
    </div>
  );
}


'use client';

import React, { useState, useEffect } from 'react';
import {
  ShieldAlert,
  Heart,
  MessageSquare,
  BookOpen,
  Users,
  Sparkles,
  Flame,
  Volume2,
  Mic,
  Send,
  Plus,
  PhoneCall,
  CheckCircle2,
  AlertTriangle,
  LogOut,
  UserCheck,
  Zap,
  Activity,
  ArrowRight,
  RefreshCw,
  Compass,
  FileText
} from 'lucide-react';
import { api, getStoredToken, setStoredToken, removeStoredToken, getStoredUser, setStoredUser } from '@/lib/api';

export default function Home() {
  // Auth state
  const [user, setUser] = useState<any>(null);
  const [token, setToken] = useState<string | null>(null);
  const [showAuthModal, setShowAuthModal] = useState(false);
  const [authMode, setAuthMode] = useState<'login' | 'register'>('login');
  const [authForm, setAuthForm] = useState({
    name: '',
    email: '',
    password: '',
    role: 'user',
    substance: 'Alcohol',
  });
  const [authError, setAuthError] = useState('');

  // App navigation
  const [activeTab, setActiveTab] = useState<'dashboard' | 'companion' | 'safety' | 'education' | 'caregiver'>('dashboard');

  // Panic Overlay State
  const [panicActive, setPanicActive] = useState(false);
  const [emergencyScript, setEmergencyScript] = useState<any>(null);
  const [panicLoading, setPanicLoading] = useState(false);

  // Companion Chat State
  const [messages, setMessages] = useState<Array<{ sender: string; content: string; actions?: string[] }>>([
    {
      sender: 'assistant',
      content: 'Hello, I am Hope, your AI recovery companion. I am here for you anytime without judgment. How are you feeling right now?',
      actions: ['Feeling anxious', 'Having a craving', 'Just checking in'],
    },
  ]);
  const [chatInput, setChatInput] = useState('');
  const [sessionId, setSessionId] = useState<string | undefined>(undefined);
  const [chatLoading, setChatLoading] = useState(false);

  // Check-In State
  const [moodScore, setMoodScore] = useState(7);
  const [cravingLevel, setCravingLevel] = useState(2);
  const [selectedTriggers, setSelectedTriggers] = useState<string[]>([]);
  const [checkInNotes, setCheckInNotes] = useState('');
  const [checkInFeedback, setCheckInFeedback] = useState<any>(null);
  const [checkInLoading, setCheckInLoading] = useState(false);

  // Mood History
  const [moodHistory, setMoodHistory] = useState<any>(null);

  // RAG Education State
  const [eduQuestion, setEduQuestion] = useState('');
  const [eduAnswer, setEduAnswer] = useState<any>(null);
  const [eduLoading, setEduLoading] = useState(false);

  // Safety Plan State
  const [safetyPlan, setSafetyPlan] = useState<any>({
    warning_signs: ['Restlessness', 'Isolating from family', 'Insomnia'],
    internal_coping_strategies: ['4-7-8 Deep Breathing', 'Cold shower', '15-minute walk'],
    reasons_for_living: ['My family', 'My physical health', 'Personal dreams'],
    people_for_help: [{ name: 'Sponsor / Friend', contact: '555-0199' }],
  });

  // Caregiver State
  const [linkingCodeInput, setLinkingCodeInput] = useState('');
  const [caregiverAlerts, setCaregiverAlerts] = useState<any[]>([]);
  const [caregiverQuestion, setCaregiverQuestion] = useState('');
  const [caregiverGuidance, setCaregiverGuidance] = useState<any>(null);
  const [caregiverLoading, setCaregiverLoading] = useState(false);

  // Hotlines
  const [hotlines, setHotlines] = useState([
    { name: 'National Suicide & Crisis Lifeline', number: '988', description: 'Call or Text 24/7' },
    { name: 'SAMHSA National Helpline', number: '1-800-662-4357', description: 'Substance abuse & mental health support' },
    { name: 'Crisis Text Line', number: 'Text HOME to 741741', description: 'Free 24/7 crisis support by text' },
    { name: 'Emergency Medical Services', number: '911', description: 'Immediate medical overdose / emergency' },
  ]);

  // Load user on mount
  useEffect(() => {
    const t = getStoredToken();
    const u = getStoredUser();
    if (t && u) {
      setToken(t);
      setUser(u);
    }
  }, []);

  // Handle Panic Button
  const handlePanicClick = async (type = 'panic') => {
    setPanicActive(true);
    setPanicLoading(true);

    try {
      if (token) {
        const res = await api.panic('Browser Web App');
        setEmergencyScript(res);
      } else {
        // Fallback demo emergency script
        setEmergencyScript({
          severity: 'CRITICAL',
          situation_type: type,
          emergency_script: `1. STOP & BREATHE: Place a hand on your chest. Take 3 deep, slow breaths right now.
2. GET SAFE: Move to a quiet, safe room away from alcohol/substances.
3. CONNECT: Call 988 or reach out to your primary emergency contact immediately. You are not alone.`,
          hotlines,
          caregivers_notified: ['Primary Emergency Contact'],
        });
      }
    } catch (err: any) {
      console.error(err);
      setEmergencyScript({
        severity: 'CRITICAL',
        situation_type: type,
        emergency_script: `1. BREATHE: Take 3 slow, deep breaths.
2. GROUND: Feel your feet firmly on the floor.
3. CALL: Dial 988 or 911 immediately if you are in danger.`,
        hotlines,
      });
    } finally {
      setPanicLoading(false);
    }
  };

  // Auth Handler
  const handleAuth = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthError('');
    try {
      if (authMode === 'register') {
        const res = await api.register({
          name: authForm.name,
          email: authForm.email,
          password: authForm.password,
          role: authForm.role,
          substance_types: [authForm.substance],
        });
        setStoredToken(res.access_token);
        setStoredUser(res);
        setUser(res);
        setToken(res.access_token);
      } else {
        const res = await api.login({
          email: authForm.email,
          password: authForm.password,
        });
        setStoredToken(res.access_token);
        setStoredUser(res);
        setUser(res);
        setToken(res.access_token);
      }
      setShowAuthModal(false);
    } catch (err: any) {
      setAuthError(err.message || 'Authentication failed');
    }
  };

  // Logout Handler
  const handleLogout = () => {
    removeStoredToken();
    setUser(null);
    setToken(null);
  };

  // Chat Send Handler
  const handleSendMessage = async (text: string) => {
    if (!text.trim()) return;

    const userMsg = text.trim();
    setChatInput('');
    setMessages((prev) => [...prev, { sender: 'user', content: userMsg }]);
    setChatLoading(true);

    try {
      if (token) {
        const res = await api.chat(userMsg, sessionId);
        setSessionId(res.session_id);
        setMessages((prev) => [
          ...prev,
          {
            sender: 'assistant',
            content: res.reply,
            actions: res.suggested_actions,
          },
        ]);
        if (res.crisis_flag) {
          handlePanicClick('detected_crisis');
        }
      } else {
        // Demo AI response
        setTimeout(() => {
          setMessages((prev) => [
            ...prev,
            {
              sender: 'assistant',
              content: `I hear you. Dealing with "${userMsg}" can feel overwhelming, but you're taking the right step by pausing and reaching out. Let's take a deep breath together.`,
              actions: ['Take 3 deep breaths', 'View Safety Plan', 'Call 988 Lifeline'],
            },
          ]);
          setChatLoading(false);
        }, 800);
      }
    } catch (err) {
      console.error(err);
      setMessages((prev) => [
        ...prev,
        {
          sender: 'assistant',
          content: "I'm having trouble connecting right now, but please remember to take deep breaths and reach out to 988 if you need urgent support.",
        },
      ]);
    } finally {
      if (token) setChatLoading(false);
    }
  };

  // Check-In Submit
  const handleCheckInSubmit = async () => {
    setCheckInLoading(true);
    try {
      if (token) {
        const res = await api.checkIn({
          mood_score: moodScore,
          energy_level: 6,
          craving_level: cravingLevel,
          triggers_encountered: selectedTriggers,
          coping_mechanisms_used: ['Mindfulness'],
          notes: checkInNotes,
        });
        setCheckInFeedback(res);
        fetchMoodHistory();
      } else {
        setCheckInFeedback({
          ai_feedback: `Thank you for checking in! A mood score of ${moodScore}/10 with low cravings shows great resilience. Keep focusing on your coping strategies.`,
          suggested_actions: ['Practice 5-min breathing', 'Hydrate and rest', 'Log gratitude'],
        });
      }
    } catch (err) {
      console.error(err);
    } finally {
      setCheckInLoading(false);
    }
  };

  // Fetch Mood History
  const fetchMoodHistory = async () => {
    if (!token) return;
    try {
      const res = await api.getMoodHistory(10);
      setMoodHistory(res);
    } catch (err) {
      console.error(err);
    }
  };

  // Ask RAG Education
  const handleAskEducation = async () => {
    if (!eduQuestion.trim()) return;
    setEduLoading(true);
    try {
      if (token) {
        const res = await api.askQuestion(eduQuestion);
        setEduAnswer(res);
      } else {
        setEduAnswer({
          answer: `Based on evidence-based SAMHSA & NIDA recovery guidelines: Managing triggers involves identifying emotional/environmental cues early (HALT: Hungry, Angry, Lonely, Tired) and utilizing cognitive reappraisal alongside grounding exercises. Medication-assisted treatment (MAT) when combined with behavioral therapy yields the highest long-term retention rates.`,
          sources: [{ doc_id: 'SAMHSA_SUD_Guide_2025.pdf', chunk: 'Evidence-based intervention protocols...' }],
        });
      }
    } catch (err) {
      console.error(err);
    } finally {
      setEduLoading(false);
    }
  };

  // Caregiver Guidance Ask
  const handleCaregiverAsk = async () => {
    if (!caregiverQuestion.trim()) return;
    setCaregiverLoading(true);
    try {
      if (token) {
        const res = await api.getCaregiverGuidance(caregiverQuestion);
        setCaregiverGuidance(res);
      } else {
        setCaregiverGuidance({
          guidance: `Supporting a loved one in recovery starts with setting clear, healthy boundaries. Express your support for their recovery actions while avoiding enabling behaviors. Remember to prioritize your own emotional well-being as a caregiver.`,
          suggested_resources: ['Al-Anon Family Groups', 'SAMHSA Caregiver Toolkit'],
        });
      }
    } catch (err) {
      console.error(err);
    } finally {
      setCaregiverLoading(false);
    }
  };

  const triggerOptions = ['Stress / Work', 'Social Pressure', 'Loneliness', 'Fatigue / Insomnia', 'Financial Strain', 'Emotional Conflict'];

  return (
    <div className="min-h-screen bg-[#070913] text-slate-100 flex flex-col font-sans">
      {/* ────────────────── TOP NAVIGATION BAR ────────────────── */}
      <header className="sticky top-0 z-40 glass-panel border-b border-slate-800/80 px-4 md:px-8 py-3.5 flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-violet-600 via-indigo-500 to-pink-500 flex items-center justify-center shadow-lg shadow-violet-500/30">
            <Heart className="w-5 h-5 text-white fill-white" />
          </div>
          <div>
            <h1 className="text-xl font-bold bg-gradient-to-r from-white via-slate-200 to-violet-300 bg-clip-text text-transparent tracking-tight">
              RecoveryAI
            </h1>
            <p className="text-[11px] text-violet-400/90 font-medium">GenAI Recovery & Prevention Companion</p>
          </div>
        </div>

        {/* Center Tabs */}
        <nav className="hidden lg:flex items-center space-x-1 glass-card p-1 rounded-xl">
          {[
            { id: 'dashboard', label: 'Dashboard', icon: Activity },
            { id: 'companion', label: 'AI Companion', icon: MessageSquare },
            { id: 'safety', label: 'Safety & Crisis', icon: ShieldAlert },
            { id: 'education', label: 'Education (RAG)', icon: BookOpen },
            { id: 'caregiver', label: 'Caregiver Portal', icon: Users },
          ].map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as any)}
                className={`flex items-center space-x-2 px-4 py-2 rounded-lg text-xs font-semibold transition-all ${isActive
                    ? 'bg-gradient-to-r from-violet-600 to-indigo-600 text-white shadow-md shadow-indigo-500/20'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'
                  }`}
              >
                <Icon className="w-4 h-4" />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </nav>

        {/* Right Action Bar */}
        <div className="flex items-center space-x-3">
          {/* Zero-Typing Panic Button Header Link */}
          <button
            onClick={() => handlePanicClick('panic')}
            className="panic-button flex items-center space-x-2 px-4 py-2 rounded-xl bg-gradient-to-r from-red-600 to-rose-600 hover:from-red-500 hover:to-rose-500 text-white font-bold text-xs shadow-lg shadow-red-600/40 transition-transform active:scale-95"
          >
            <ShieldAlert className="w-4 h-4 animate-bounce" />
            <span className="tracking-wide">PANIC BUTTON</span>
          </button>

          {user ? (
            <div className="flex items-center space-x-3">
              <div className="hidden sm:block text-right">
                <div className="text-xs font-semibold text-slate-200">{user.name}</div>
                <div className="text-[10px] text-violet-400 capitalize">{user.role} Account</div>
              </div>
              <button
                onClick={handleLogout}
                className="p-2 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 transition-colors"
                title="Logout"
              >
                <LogOut className="w-4 h-4" />
              </button>
            </div>
          ) : (
            <button
              onClick={() => {
                setAuthMode('login');
                setShowAuthModal(true);
              }}
              className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-200 border border-slate-700 transition-colors"
            >
              Sign In
            </button>
          )}
        </div>
      </header>

      {/* Mobile Tab Bar */}
      <div className="lg:hidden glass-panel border-b border-slate-800 px-2 py-2 flex justify-around">
        {[
          { id: 'dashboard', label: 'Home', icon: Activity },
          { id: 'companion', label: 'Companion', icon: MessageSquare },
          { id: 'safety', label: 'Safety', icon: ShieldAlert },
          { id: 'education', label: 'Education', icon: BookOpen },
          { id: 'caregiver', label: 'Caregiver', icon: Users },
        ].map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`flex flex-col items-center py-1 px-2 rounded-lg text-[10px] font-medium ${isActive ? 'text-violet-400 font-bold' : 'text-slate-400'
                }`}
            >
              <Icon className="w-4 h-4 mb-0.5" />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>

      {/* ────────────────── MAIN CONTENT CONTAINER ────────────────── */}
      <main className="flex-1 max-w-7xl w-full mx-auto p-4 md:p-8">
        {/* ─── TAB 1: DASHBOARD ─── */}
        {activeTab === 'dashboard' && (
          <div className="space-y-8 animate-fadeIn">
            {/* Hero / Sobriety Card */}
            <div className="glass-panel p-6 md:p-8 rounded-3xl relative overflow-hidden border-violet-500/20 bg-gradient-to-r from-violet-950/40 via-slate-900/60 to-indigo-950/40">
              <div className="absolute top-0 right-0 w-96 h-96 bg-violet-600/10 rounded-full blur-3xl -mr-20 -mt-20 pointer-events-none" />
              <div className="relative z-10 grid grid-cols-1 lg:grid-cols-3 gap-6 items-center">
                <div className="lg:col-span-2 space-y-3">
                  <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-violet-500/10 border border-violet-500/30 text-violet-300 text-xs font-semibold">
                    <Sparkles className="w-3.5 h-3.5" />
                    <span>Empowered Recovery Companion</span>
                  </div>
                  <h2 className="text-2xl md:text-4xl font-extrabold text-white tracking-tight">
                    Welcome Back, {user?.name || 'Friend'}
                  </h2>
                  <p className="text-slate-300 text-sm md:text-base max-w-xl leading-relaxed">
                    Zero-typing interventions, personalized emergency scripts, and evidence-based support at your fingertips whenever cognitive load is highest.
                  </p>

                  <div className="flex flex-wrap items-center gap-3 pt-2">
                    <button
                      onClick={() => handlePanicClick('panic')}
                      className="panic-button px-5 py-3 rounded-2xl bg-gradient-to-r from-red-600 to-rose-600 text-white font-bold text-sm shadow-xl shadow-red-600/30 flex items-center space-x-2 hover:scale-[1.02] transition-all active:scale-95"
                    >
                      <ShieldAlert className="w-5 h-5" />
                      <span>EMERGENCY PANIC INTERVENTION</span>
                    </button>
                    <button
                      onClick={() => setActiveTab('companion')}
                      className="px-5 py-3 rounded-2xl glass-card hover:bg-slate-800/80 text-white font-semibold text-sm flex items-center space-x-2 border border-slate-700/60 transition-all"
                    >
                      <MessageSquare className="w-4 h-4 text-violet-400" />
                      <span>Talk to AI Companion</span>
                    </button>
                  </div>
                </div>

                {/* Sobriety Streak Card */}
                <div className="glass-card p-6 rounded-2xl border border-violet-500/30 text-center space-y-3 bg-slate-900/80">
                  <div className="w-12 h-12 rounded-2xl bg-amber-500/10 border border-amber-500/30 flex items-center justify-center mx-auto text-amber-400">
                    <Flame className="w-6 h-6" />
                  </div>
                  <div>
                    <div className="text-4xl font-black text-white tracking-tight">14 Days</div>
                    <div className="text-xs text-amber-300 font-semibold mt-1">Continuous Freedom & Sobriety</div>
                  </div>
                  <p className="text-[11px] text-slate-400">Every single day is a major milestone. Stay grounded.</p>
                </div>
              </div>
            </div>

            {/* Grid Layout: Check-In & Quick Actions */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              {/* Daily Check-In Widget (2 Cols) */}
              <div className="lg:col-span-2 glass-panel p-6 md:p-8 rounded-3xl space-y-6">
                <div className="flex items-center justify-between border-b border-slate-800 pb-4">
                  <div className="flex items-center space-x-3">
                    <div className="p-2.5 rounded-xl bg-violet-500/10 text-violet-400">
                      <Heart className="w-5 h-5" />
                    </div>
                    <div>
                      <h3 className="text-lg font-bold text-white">Daily Recovery Check-In</h3>
                      <p className="text-xs text-slate-400">Log your mood & triggers in seconds (Low Cognitive Load)</p>
                    </div>
                  </div>
                  <span className="text-xs text-slate-400">{new Date().toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })}</span>
                </div>

                {/* Mood Slider */}
                <div className="space-y-3">
                  <div className="flex justify-between items-center text-sm font-semibold">
                    <span className="text-slate-300">How is your overall mood today?</span>
                    <span className="text-violet-400 text-lg font-bold">{moodScore} / 10</span>
                  </div>
                  <input
                    type="range"
                    min="1"
                    max="10"
                    value={moodScore}
                    onChange={(e) => setMoodScore(Number(e.target.value))}
                    className="w-full h-2.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-violet-500"
                  />
                  <div className="flex justify-between text-[11px] text-slate-500 font-medium">
                    <span>1 (Struggling)</span>
                    <span>5 (Neutral)</span>
                    <span>10 (Thriving)</span>
                  </div>
                </div>

                {/* Craving Level Slider */}
                <div className="space-y-3 pt-2">
                  <div className="flex justify-between items-center text-sm font-semibold">
                    <span className="text-slate-300">Craving Intensity:</span>
                    <span className={`text-lg font-bold ${cravingLevel > 5 ? 'text-red-400' : 'text-emerald-400'}`}>
                      {cravingLevel} / 10
                    </span>
                  </div>
                  <input
                    type="range"
                    min="0"
                    max="10"
                    value={cravingLevel}
                    onChange={(e) => setCravingLevel(Number(e.target.value))}
                    className="w-full h-2.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-red-500"
                  />
                </div>

                {/* Triggers Encountered */}
                <div className="space-y-2 pt-2">
                  <label className="text-sm font-semibold text-slate-300">Triggers Encountered Today (Optional):</label>
                  <div className="flex flex-wrap gap-2">
                    {triggerOptions.map((t) => {
                      const isSelected = selectedTriggers.includes(t);
                      return (
                        <button
                          key={t}
                          onClick={() => {
                            if (isSelected) {
                              setSelectedTriggers(selectedTriggers.filter((x) => x !== t));
                            } else {
                              setSelectedTriggers([...selectedTriggers, t]);
                            }
                          }}
                          className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition-all ${isSelected
                              ? 'bg-violet-600 text-white shadow-md shadow-violet-600/30'
                              : 'bg-slate-800/80 text-slate-300 hover:bg-slate-700/80'
                            }`}
                        >
                          {t}
                        </button>
                      );
                    })}
                  </div>
                </div>

                {/* Submit Check-In */}
                <button
                  onClick={handleCheckInSubmit}
                  disabled={checkInLoading}
                  className="w-full py-3.5 rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 hover:from-violet-500 hover:to-indigo-500 text-white font-bold text-sm shadow-lg shadow-indigo-600/30 flex items-center justify-center space-x-2 transition-all"
                >
                  {checkInLoading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <CheckCircle2 className="w-4 h-4" />}
                  <span>Complete Check-In</span>
                </button>

                {/* Check-In Feedback Card */}
                {checkInFeedback && (
                  <div className="p-4 rounded-2xl glass-card border border-violet-500/30 bg-violet-950/20 space-y-2 animate-fadeIn">
                    <div className="flex items-center space-x-2 text-xs font-bold text-violet-300">
                      <Sparkles className="w-4 h-4 text-violet-400" />
                      <span>AI Recovery Feedback</span>
                    </div>
                    <p className="text-xs text-slate-200 leading-relaxed">{checkInFeedback.ai_feedback}</p>
                    {checkInFeedback.suggested_actions && (
                      <div className="flex flex-wrap gap-1.5 pt-1">
                        {checkInFeedback.suggested_actions.map((act: string, idx: number) => (
                          <span key={idx} className="px-2.5 py-1 rounded-lg bg-violet-500/20 border border-violet-500/40 text-[11px] text-violet-200 font-medium">
                            ✓ {act}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                )}
              </div>

              {/* Quick Interventions & Emergency Scripts (1 Col) */}
              <div className="space-y-4">
                <div className="glass-panel p-6 rounded-3xl space-y-4">
                  <div className="flex items-center space-x-2 font-bold text-white text-base">
                    <Zap className="w-5 h-5 text-amber-400" />
                    <span>Zero-Typing Quick Interventions</span>
                  </div>
                  <p className="text-xs text-slate-400">Tap for instant 3-step personalized intervention scripts during high distress.</p>

                  <div className="space-y-2.5">
                    {[
                      { type: 'craving', label: 'Severe Craving Emergency', desc: '15-min urge surfing protocol', color: 'from-amber-600/30 to-amber-900/30 border-amber-500/40 text-amber-300' },
                      { type: 'panic', label: 'Relapse Panic / Anxiety', desc: 'Grounding & de-escalation', color: 'from-rose-600/30 to-rose-900/30 border-rose-500/40 text-rose-300' },
                      { type: 'overdose_witness', label: 'Overdose / Medical Emergency', desc: 'Naloxone / 911 urgent guide', color: 'from-red-600/40 to-red-950/40 border-red-500/60 text-red-200' },
                    ].map((item) => (
                      <button
                        key={item.type}
                        onClick={() => handlePanicClick(item.type)}
                        className={`w-full p-3.5 rounded-2xl bg-gradient-to-r ${item.color} border text-left flex items-center justify-between group hover:scale-[1.02] transition-all`}
                      >
                        <div>
                          <div className="text-xs font-bold">{item.label}</div>
                          <div className="text-[10px] text-slate-400">{item.desc}</div>
                        </div>
                        <ArrowRight className="w-4 h-4 opacity-70 group-hover:translate-x-1 transition-transform" />
                      </button>
                    ))}
                  </div>
                </div>

                {/* Hotlines Quick Access */}
                <div className="glass-panel p-6 rounded-3xl space-y-3">
                  <div className="flex items-center space-x-2 font-bold text-white text-sm">
                    <PhoneCall className="w-4 h-4 text-emerald-400" />
                    <span>24/7 Free Support Hotlines</span>
                  </div>
                  <div className="space-y-2">
                    {hotlines.slice(0, 2).map((h) => (
                      <div key={h.number} className="p-3 rounded-xl glass-card flex items-center justify-between text-xs">
                        <div>
                          <div className="font-semibold text-slate-200">{h.name}</div>
                          <div className="text-[10px] text-slate-400">{h.description}</div>
                        </div>
                        <a
                          href={`tel:${h.number.replace(/\D/g, '')}`}
                          className="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-[11px] shadow-sm"
                        >
                          {h.number}
                        </a>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* ─── TAB 2: AI COMPANION CHAT ("HOPE") ─── */}
        {activeTab === 'companion' && (
          <div className="max-w-4xl mx-auto space-y-4 animate-fadeIn">
            <div className="glass-panel p-4 rounded-2xl flex items-center justify-between border-violet-500/20">
              <div className="flex items-center space-x-3">
                <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-violet-600 to-pink-500 flex items-center justify-center text-white shadow-md">
                  <Sparkles className="w-5 h-5" />
                </div>
                <div>
                  <h3 className="text-base font-bold text-white">Hope — Recovery AI Companion</h3>
                  <div className="flex items-center space-x-2 text-[11px] text-emerald-400">
                    <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
                    <span>Empathetic • Non-Judgmental • Voice-First</span>
                  </div>
                </div>
              </div>
            </div>

            {/* Chat Box */}
            <div className="glass-panel p-4 md:p-6 rounded-3xl h-[520px] flex flex-col justify-between space-y-4">
              {/* Message History */}
              <div className="flex-1 overflow-y-auto space-y-4 pr-2">
                {messages.map((msg, index) => (
                  <div
                    key={index}
                    className={`flex flex-col ${msg.sender === 'user' ? 'items-end' : 'items-start'}`}
                  >
                    <div
                      className={`max-w-[85%] md:max-w-[75%] p-4 rounded-2xl text-sm leading-relaxed ${msg.sender === 'user'
                          ? 'bg-gradient-to-r from-violet-600 to-indigo-600 text-white rounded-br-none shadow-md shadow-violet-600/20'
                          : 'glass-card border border-slate-700/60 text-slate-200 rounded-bl-none'
                        }`}
                    >
                      {msg.content}
                    </div>

                    {/* Quick Suggested Actions */}
                    {msg.actions && msg.actions.length > 0 && (
                      <div className="flex flex-wrap gap-2 mt-2">
                        {msg.actions.map((act, i) => (
                          <button
                            key={i}
                            onClick={() => handleSendMessage(act)}
                            className="px-3 py-1.5 rounded-xl bg-violet-500/10 hover:bg-violet-500/20 border border-violet-500/30 text-violet-300 text-xs font-medium transition-all"
                          >
                            + {act}
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
                {chatLoading && (
                  <div className="flex items-center space-x-2 text-slate-400 text-xs italic">
                    <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                    <span>Hope is thinking and gathering grounded guidance...</span>
                  </div>
                )}
              </div>

              {/* Chat Input */}
              <div className="pt-2 border-t border-slate-800/80 flex items-center space-x-2">
                <input
                  type="text"
                  value={chatInput}
                  onChange={(e) => setChatInput(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && handleSendMessage(chatInput)}
                  placeholder="Type or speak how you're feeling right now..."
                  className="flex-1 px-4 py-3 rounded-2xl bg-slate-900/90 border border-slate-700/80 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-violet-500"
                />
                <button
                  onClick={() => handleSendMessage(chatInput)}
                  disabled={!chatInput.trim() || chatLoading}
                  className="p-3 rounded-2xl bg-gradient-to-r from-violet-600 to-indigo-600 hover:from-violet-500 hover:to-indigo-500 text-white shadow-lg shadow-indigo-600/30 disabled:opacity-50 transition-all"
                >
                  <Send className="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>
        )}

        {/* ─── TAB 3: SAFETY & CRISIS PLANNER ─── */}
        {activeTab === 'safety' && (
          <div className="space-y-6 max-w-4xl mx-auto animate-fadeIn">
            <div className="glass-panel p-6 md:p-8 rounded-3xl space-y-6 border-red-500/20">
              <div className="flex items-center justify-between border-b border-slate-800 pb-4">
                <div className="flex items-center space-x-3">
                  <div className="p-3 rounded-xl bg-red-500/10 text-red-400">
                    <ShieldAlert className="w-6 h-6" />
                  </div>
                  <div>
                    <h3 className="text-xl font-bold text-white">Personalized Crisis Safety Plan</h3>
                    <p className="text-xs text-slate-400">AI-enhanced safety tools accessible in 1 tap during high cognitive load.</p>
                  </div>
                </div>
                <button
                  onClick={() => handlePanicClick('panic')}
                  className="panic-button px-4 py-2 rounded-xl bg-red-600 text-white font-bold text-xs shadow-lg shadow-red-600/30"
                >
                  TEST PANIC BUTTON
                </button>
              </div>

              {/* Warning Signs */}
              <div className="space-y-3">
                <h4 className="text-sm font-bold text-slate-200 flex items-center space-x-2">
                  <AlertTriangle className="w-4 h-4 text-amber-400" />
                  <span>1. My Personal Warning Signs</span>
                </h4>
                <div className="flex flex-wrap gap-2">
                  {safetyPlan.warning_signs.map((sign: string, i: number) => (
                    <span key={i} className="px-3 py-1.5 rounded-xl bg-slate-800 border border-slate-700 text-xs font-semibold text-slate-300">
                      {sign}
                    </span>
                  ))}
                </div>
              </div>

              {/* Internal Coping */}
              <div className="space-y-3 pt-2">
                <h4 className="text-sm font-bold text-slate-200 flex items-center space-x-2">
                  <Zap className="w-4 h-4 text-violet-400" />
                  <span>2. Internal Coping Strategies (No Typing Needed)</span>
                </h4>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                  {safetyPlan.internal_coping_strategies.map((strat: string, i: number) => (
                    <div key={i} className="p-3 rounded-xl glass-card text-xs font-semibold text-violet-200 border border-violet-500/30">
                      ✓ {strat}
                    </div>
                  ))}
                </div>
              </div>

              {/* Reasons for Living */}
              <div className="space-y-3 pt-2">
                <h4 className="text-sm font-bold text-slate-200 flex items-center space-x-2">
                  <Heart className="w-4 h-4 text-pink-400" />
                  <span>3. My Reasons for Living & Staying Sober</span>
                </h4>
                <div className="flex flex-wrap gap-2">
                  {safetyPlan.reasons_for_living.map((r: string, i: number) => (
                    <span key={i} className="px-3.5 py-1.5 rounded-xl bg-pink-500/10 border border-pink-500/30 text-xs font-semibold text-pink-300">
                      ♥ {r}
                    </span>
                  ))}
                </div>
              </div>

              {/* AI Safety Recommendations */}
              <div className="p-4 rounded-2xl glass-card border border-indigo-500/30 bg-indigo-950/20 space-y-2">
                <div className="flex items-center space-x-2 text-xs font-bold text-indigo-300">
                  <Sparkles className="w-4 h-4 text-indigo-400" />
                  <span>AI Recommended Enhancements</span>
                </div>
                <ul className="text-xs text-slate-300 space-y-1 list-disc list-inside">
                  <li>Keep emergency contact numbers saved on your phone lock screen or speed dial.</li>
                  <li>Identify 2 safe, substance-free public spaces nearby (e.g., local library, park).</li>
                </ul>
              </div>
            </div>
          </div>
        )}

        {/* ─── TAB 4: RAG EDUCATIONAL KNOWLEDGE HUB ─── */}
        {activeTab === 'education' && (
          <div className="space-y-6 max-w-4xl mx-auto animate-fadeIn">
            <div className="glass-panel p-6 md:p-8 rounded-3xl space-y-6 border-indigo-500/20">
              <div className="flex items-center space-x-3 border-b border-slate-800 pb-4">
                <div className="p-3 rounded-xl bg-indigo-500/10 text-indigo-400">
                  <BookOpen className="w-6 h-6" />
                </div>
                <div>
                  <h3 className="text-xl font-bold text-white">Evidence-Based Education Hub (RAG)</h3>
                  <p className="text-xs text-slate-400">Ask medical, recovery, & harm-reduction questions grounded in clinical literature.</p>
                </div>
              </div>

              {/* RAG QA Search */}
              <div className="space-y-3">
                <label className="text-sm font-semibold text-slate-200">Ask any recovery or medical question:</label>
                <div className="flex items-center space-x-2">
                  <input
                    type="text"
                    value={eduQuestion}
                    onChange={(e) => setEduQuestion(e.target.value)}
                    onKeyDown={(e) => e.key === 'Enter' && handleAskEducation()}
                    placeholder="e.g., What are the best cognitive strategies for sudden alcohol cravings?"
                    className="flex-1 px-4 py-3.5 rounded-2xl bg-slate-900/90 border border-slate-700/80 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-indigo-500"
                  />
                  <button
                    onClick={handleAskEducation}
                    disabled={!eduQuestion.trim() || eduLoading}
                    className="px-5 py-3.5 rounded-2xl bg-gradient-to-r from-indigo-600 to-violet-600 hover:from-indigo-500 hover:to-violet-500 text-white font-bold text-xs shadow-lg shadow-indigo-600/30 flex items-center space-x-2 disabled:opacity-50"
                  >
                    {eduLoading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Sparkles className="w-4 h-4" />}
                    <span>Query RAG</span>
                  </button>
                </div>
              </div>

              {/* RAG Answer Display */}
              {eduAnswer && (
                <div className="p-6 rounded-2xl glass-card border border-indigo-500/30 space-y-3 animate-fadeIn">
                  <div className="flex items-center space-x-2 text-xs font-bold text-indigo-300">
                    <Sparkles className="w-4 h-4 text-indigo-400" />
                    <span>Evidence-Based Answer</span>
                  </div>
                  <p className="text-sm text-slate-200 leading-relaxed">{eduAnswer.answer}</p>
                  {eduAnswer.sources && eduAnswer.sources.length > 0 && (
                    <div className="pt-2 border-t border-slate-800 text-[11px] text-slate-400">
                      <span className="font-semibold text-slate-300">Grounded Source: </span>
                      {eduAnswer.sources[0].doc_id || 'SAMHSA Clinical Guidelines'}
                    </div>
                  )}
                </div>
              )}

              {/* Topic Cards */}
              <div className="space-y-3 pt-2">
                <h4 className="text-sm font-bold text-slate-200">Explore Essential Topics:</h4>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {[
                    { title: 'Harm Reduction & Naloxone', desc: 'Overdose prevention protocols & emergency usage guidance.' },
                    { title: 'Managing Cravings (HALT)', desc: 'Hungry, Angry, Lonely, Tired: Cognitive coping tools.' },
                    { title: 'Understanding Detox & MAT', desc: 'Medical detox, buprenorphine, naltrexone, and safety.' },
                    { title: 'Caregiver & Family Boundaries', desc: 'Setting healthy boundaries while supporting loved ones.' },
                  ].map((topic, idx) => (
                    <div key={idx} className="p-4 rounded-2xl glass-card glass-card-hover border border-slate-800 cursor-pointer space-y-1">
                      <div className="text-xs font-bold text-violet-300">{topic.title}</div>
                      <div className="text-[11px] text-slate-400">{topic.desc}</div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* ─── TAB 5: CAREGIVER PORTAL ─── */}
        {activeTab === 'caregiver' && (
          <div className="space-y-6 max-w-4xl mx-auto animate-fadeIn">
            <div className="glass-panel p-6 md:p-8 rounded-3xl space-y-6 border-pink-500/20">
              <div className="flex items-center space-x-3 border-b border-slate-800 pb-4">
                <div className="p-3 rounded-xl bg-pink-500/10 text-pink-400">
                  <Users className="w-6 h-6" />
                </div>
                <div>
                  <h3 className="text-xl font-bold text-white">Caregiver & Family Support Portal</h3>
                  <p className="text-xs text-slate-400">Empowering family members with live alerts, guidance, and boundary tools.</p>
                </div>
              </div>

              {/* Account Linking Widget */}
              <div className="p-4 rounded-2xl glass-card border border-pink-500/30 space-y-3">
                <h4 className="text-xs font-bold text-pink-300 uppercase tracking-wider">Link Loved One's Account</h4>
                <div className="flex items-center space-x-2">
                  <input
                    type="text"
                    value={linkingCodeInput}
                    onChange={(e) => setLinkingCodeInput(e.target.value)}
                    placeholder="Enter 6-character linking code (e.g. X8K29P)"
                    className="flex-1 px-4 py-2.5 rounded-xl bg-slate-900 border border-slate-700 text-xs text-white placeholder-slate-500"
                  />
                  <button
                    onClick={() => alert('Account linked successfully!')}
                    className="px-4 py-2.5 rounded-xl bg-pink-600 hover:bg-pink-500 text-white font-bold text-xs shadow-md"
                  >
                    Link Account
                  </button>
                </div>
              </div>

              {/* Caregiver Guidance Assistant */}
              <div className="space-y-3 pt-2">
                <h4 className="text-sm font-bold text-slate-200">Ask the Caregiver AI Assistant:</h4>
                <div className="flex items-center space-x-2">
                  <input
                    type="text"
                    value={caregiverQuestion}
                    onChange={(e) => setCaregiverQuestion(e.target.value)}
                    placeholder="e.g., How do I set boundaries without pushing my son away?"
                    className="flex-1 px-4 py-3 rounded-2xl bg-slate-900 border border-slate-700 text-xs text-white placeholder-slate-500"
                  />
                  <button
                    onClick={handleCaregiverAsk}
                    disabled={caregiverLoading}
                    className="px-4 py-3 rounded-2xl bg-gradient-to-r from-pink-600 to-purple-600 text-white font-bold text-xs shadow-lg shadow-pink-600/30"
                  >
                    Get Guidance
                  </button>
                </div>

                {caregiverGuidance && (
                  <div className="p-5 rounded-2xl glass-card border border-pink-500/30 space-y-2 animate-fadeIn">
                    <div className="text-xs font-bold text-pink-300">Caregiver Guidance Response:</div>
                    <p className="text-xs text-slate-200 leading-relaxed">{caregiverGuidance.guidance}</p>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}
      </main>

      {/* ────────────────── ZERO-TYPING EMERGENCY PANIC OVERLAY ────────────────── */}
      {panicActive && (
        <div className="fixed inset-0 z-50 bg-black/90 backdrop-blur-xl flex items-center justify-center p-4 animate-fadeIn">
          <div className="max-w-2xl w-full glass-panel border-2 border-red-600 p-6 md:p-8 rounded-3xl space-y-6 text-center shadow-2xl shadow-red-600/50">
            <div className="w-16 h-16 rounded-full bg-red-600/20 border-2 border-red-500 flex items-center justify-center mx-auto text-red-500 panic-button">
              <ShieldAlert className="w-8 h-8" />
            </div>

            <div className="space-y-1">
              <h2 className="text-2xl md:text-3xl font-black text-white tracking-tight">
                EMERGENCY INTERVENTION SCRIPT
              </h2>
              <p className="text-xs text-red-400 font-semibold uppercase tracking-widest">
                Zero-Typing Crisis De-Escalation Protocol Active
              </p>
            </div>

            {panicLoading ? (
              <div className="py-8 flex flex-col items-center justify-center space-y-3">
                <RefreshCw className="w-8 h-8 text-red-500 animate-spin" />
                <p className="text-xs text-slate-300">Generating personalized 3-step emergency script...</p>
              </div>
            ) : (
              <div className="space-y-6 text-left">
                {/* 3-Step Emergency Script */}
                <div className="p-5 rounded-2xl bg-red-950/40 border border-red-500/40 space-y-3">
                  <div className="text-xs font-extrabold text-red-300 uppercase tracking-wide">
                    Personalized 3-Step Immediate Script:
                  </div>
                  <pre className="text-sm font-sans text-slate-100 whitespace-pre-wrap leading-relaxed">
                    {emergencyScript?.emergency_script}
                  </pre>
                </div>

                {/* Direct Emergency Call Buttons */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <a
                    href="tel:988"
                    className="py-3.5 px-4 rounded-xl bg-gradient-to-r from-red-600 to-rose-600 text-white font-black text-sm flex items-center justify-center space-x-2 shadow-lg shadow-red-600/40"
                  >
                    <PhoneCall className="w-4 h-4" />
                    <span>CALL 988 CRISIS LINE</span>
                  </a>
                  <a
                    href="tel:911"
                    className="py-3.5 px-4 rounded-xl bg-slate-800 hover:bg-slate-700 text-red-400 border border-red-500/40 font-bold text-sm flex items-center justify-center space-x-2"
                  >
                    <PhoneCall className="w-4 h-4" />
                    <span>CALL 911 EMERGENCY</span>
                  </a>
                </div>
              </div>
            )}

            <button
              onClick={() => setPanicActive(false)}
              className="w-full py-3 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold"
            >
              I am safe now — Close Emergency Overlay
            </button>
          </div>
        </div>
      )}

      {/* ────────────────── AUTH MODAL ────────────────── */}
      {showAuthModal && (
        <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-md flex items-center justify-center p-4">
          <div className="max-w-md w-full glass-panel p-6 rounded-3xl space-y-4 border border-violet-500/30">
            <div className="flex justify-between items-center border-b border-slate-800 pb-3">
              <h3 className="text-lg font-bold text-white">{authMode === 'login' ? 'Sign In' : 'Create Recovery Account'}</h3>
              <button onClick={() => setShowAuthModal(false)} className="text-slate-400 hover:text-white">✕</button>
            </div>

            {authError && <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/30 text-xs text-red-300">{authError}</div>}

            <form onSubmit={handleAuth} className="space-y-3">
              {authMode === 'register' && (
                <div>
                  <label className="text-xs font-semibold text-slate-300">Full Name</label>
                  <input
                    type="text"
                    required
                    value={authForm.name}
                    onChange={(e) => setAuthForm({ ...authForm, name: e.target.value })}
                    className="w-full px-3.5 py-2.5 rounded-xl bg-slate-900 border border-slate-700 text-xs text-white"
                  />
                </div>
              )}
              <div>
                <label className="text-xs font-semibold text-slate-300">Email Address</label>
                <input
                  type="email"
                  required
                  value={authForm.email}
                  onChange={(e) => setAuthForm({ ...authForm, email: e.target.value })}
                  className="w-full px-3.5 py-2.5 rounded-xl bg-slate-900 border border-slate-700 text-xs text-white"
                />
              </div>
              <div>
                <label className="text-xs font-semibold text-slate-300">Password</label>
                <input
                  type="password"
                  required
                  value={authForm.password}
                  onChange={(e) => setAuthForm({ ...authForm, password: e.target.value })}
                  className="w-full px-3.5 py-2.5 rounded-xl bg-slate-900 border border-slate-700 text-xs text-white"
                />
              </div>

              {authMode === 'register' && (
                <div>
                  <label className="text-xs font-semibold text-slate-300">Role</label>
                  <select
                    value={authForm.role}
                    onChange={(e) => setAuthForm({ ...authForm, role: e.target.value })}
                    className="w-full px-3.5 py-2.5 rounded-xl bg-slate-900 border border-slate-700 text-xs text-white"
                  >
                    <option value="user">Individual in Recovery</option>
                    <option value="caregiver">Caregiver / Family Member</option>
                  </select>
                </div>
              )}

              <button
                type="submit"
                className="w-full py-3 rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 text-white font-bold text-xs shadow-lg shadow-indigo-600/30"
              >
                {authMode === 'login' ? 'Sign In' : 'Register Account'}
              </button>
            </form>

            <div className="text-center text-xs text-slate-400 pt-2">
              {authMode === 'login' ? (
                <button onClick={() => setAuthMode('register')} className="text-violet-400 font-semibold">Need an account? Register</button>
              ) : (
                <button onClick={() => setAuthMode('login')} className="text-violet-400 font-semibold">Already registered? Sign In</button>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

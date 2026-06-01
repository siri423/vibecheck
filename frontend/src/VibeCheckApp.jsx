import { useState, useEffect } from 'react';
import { Sparkles, MapPin, DollarSign, Users, TreeDeciduous, User, LogOut } from 'lucide-react';

export default function App() {
  // Auth State
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [currentUser, setCurrentUser] = useState(null);
  const [showLogin, setShowLogin] = useState(true);
  
  // Login Form State
  const [loginEmail, setLoginEmail] = useState('');
  const [loginPassword, setLoginPassword] = useState('');
  const [registerName, setRegisterName] = useState('');
  const [registerEmail, setRegisterEmail] = useState('');
  const [registerPassword, setRegisterPassword] = useState('');
  
  // App State
  const [moods, setMoods] = useState([]);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);

  // Form State
  const [moodId, setMoodId] = useState('');
  const [maxDistance, setMaxDistance] = useState(3);
  const [priceLevel, setPriceLevel] = useState(2);
  const [minSafety, setMinSafety] = useState(3);
  const [vibe, setVibe] = useState('any');
  const [social, setSocial] = useState('any');
  const [greenery, setGreenery] = useState(false);

  // Check for saved session on mount
  useEffect(() => {
    const savedUser = localStorage.getItem('vibecheck_user');
    if (savedUser) {
      setCurrentUser(JSON.parse(savedUser));
      setIsLoggedIn(true);
    }
  }, []);

  // Fetch moods when logged in
  useEffect(() => {
    if (isLoggedIn) {
      fetch('http://localhost:8000/moods')
        .then(res => res.json())
        .then(data => setMoods(data))
        .catch(err => console.error("Error fetching moods:", err));
    }
  }, [isLoggedIn]);

  const handleRegister = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch('http://localhost:8000/users', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: registerName,
          email: registerEmail,
          password: registerPassword
        })
      });
      
      if (res.ok) {
        const data = await res.json();
        const user = { username: registerName, email: registerEmail, user_id: data.user_id };
        setCurrentUser(user);
        localStorage.setItem('vibecheck_user', JSON.stringify(user));
        setIsLoggedIn(true);
        alert('Account created successfully! Welcome to VibeCheck! 🎉');
      } else {
        const errorData = await res.json();
        alert(errorData.detail || 'Registration failed. Email might already exist.');
      }
    } catch (err) {
      console.error('Registration error:', err);
      alert('Registration failed. Please make sure the backend is running.');
    }
  };

  const handleLogin = async (e) => {
    e.preventDefault();
    
    try {
      // Fetch all users from the database
      const res = await fetch('http://localhost:8000/users');
      
      if (!res.ok) {
        alert('Unable to connect to server. Please make sure the backend is running.');
        return;
      }
      
      const users = await res.json();
      
      // Check if user with this email exists
      const existingUser = users.find(u => u.email === loginEmail);
      
      if (!existingUser) {
        alert('❌ Email not found. Please sign up first!');
        return;
      }
      
      // In production, you would verify the password here against a hashed version
      // For this demo, we accept any password for existing emails
      
      const user = { 
        username: existingUser.username, 
        email: existingUser.email, 
        user_id: existingUser.user_id 
      };
      
      setCurrentUser(user);
      localStorage.setItem('vibecheck_user', JSON.stringify(user));
      setIsLoggedIn(true);
      
    } catch (err) {
      console.error('Login error:', err);
      alert('Login failed. Please check your connection and try again.');
    }
  };

  const handleLogout = () => {
    setIsLoggedIn(false);
    setCurrentUser(null);
    localStorage.removeItem('vibecheck_user');
    setResults(null);
  };

  const handleSearch = async (e) => {
    e.preventDefault();
    setLoading(true);

    const payload = {
      mood_id: parseInt(moodId),
      max_price_level: parseInt(priceLevel),
      max_distance: parseFloat(maxDistance),
      vibe_preference: vibe,
      social_setting_pref: social,
      prefer_greenery: greenery,
      min_safety: parseInt(minSafety),
      tag_ids: []
    };

    try {
      const res = await fetch('http://localhost:8000/recommend', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      setResults(data);
    } catch (err) {
      console.error("Error fetching recommendations:", err);
      alert('Failed to get recommendations. Make sure the backend is running!');
    } finally {
      setLoading(false);
    }
  };

  const getPriceSymbol = (level) => {
    return '$'.repeat(level);
  };

  // LOGIN/REGISTER SCREEN
  if (!isLoggedIn) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-cyan-50 via-blue-50 to-indigo-50 flex items-center justify-center p-6">
        <div className="max-w-md w-full">
          <div className="text-center mb-8">
            <div className="inline-flex items-center gap-2 mb-4">
              <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center shadow-lg">
                <Sparkles className="text-white h-8 w-8" />
              </div>
            </div>
            <h1 className="text-4xl font-bold bg-gradient-to-r from-cyan-600 to-blue-600 bg-clip-text text-transparent mb-2">
              VibeCheck
            </h1>
            <p className="text-gray-600">Find your perfect spot based on your mood</p>
          </div>

          <div className="bg-white rounded-3xl shadow-2xl p-8 border border-gray-100">
            <div className="flex gap-2 mb-6">
              <button
                onClick={() => setShowLogin(true)}
                className={`flex-1 py-2 px-4 rounded-xl font-semibold transition-all ${
                  showLogin
                    ? 'bg-gradient-to-r from-cyan-500 to-blue-600 text-white shadow-lg'
                    : 'bg-gray-100 text-gray-600'
                }`}
              >
                Login
              </button>
              <button
                onClick={() => setShowLogin(false)}
                className={`flex-1 py-2 px-4 rounded-xl font-semibold transition-all ${
                  !showLogin
                    ? 'bg-gradient-to-r from-cyan-500 to-blue-600 text-white shadow-lg'
                    : 'bg-gray-100 text-gray-600'
                }`}
              >
                Sign Up
              </button>
            </div>

            {showLogin ? (
              <form onSubmit={handleLogin} className="space-y-4">
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Email</label>
                  <input
                    type="email"
                    required
                    value={loginEmail}
                    onChange={(e) => setLoginEmail(e.target.value)}
                    className="w-full px-4 py-3 rounded-xl border-2 border-gray-200 focus:border-cyan-500 focus:outline-none transition-all"
                    placeholder="your.email@example.com"
                  />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Password</label>
                  <input
                    type="password"
                    required
                    value={loginPassword}
                    onChange={(e) => setLoginPassword(e.target.value)}
                    className="w-full px-4 py-3 rounded-xl border-2 border-gray-200 focus:border-cyan-500 focus:outline-none transition-all"
                    placeholder="••••••••"
                  />
                </div>
                <button
                  type="submit"
                  className="w-full bg-gradient-to-r from-cyan-500 to-blue-600 text-white px-6 py-3 rounded-xl font-bold shadow-lg hover:shadow-xl hover:scale-105 transition-all"
                >
                  Login
                </button>
              </form>
            ) : (
              <form onSubmit={handleRegister} className="space-y-4">
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Username</label>
                  <input
                    type="text"
                    required
                    value={registerName}
                    onChange={(e) => setRegisterName(e.target.value)}
                    className="w-full px-4 py-3 rounded-xl border-2 border-gray-200 focus:border-cyan-500 focus:outline-none transition-all"
                    placeholder="John Doe"
                  />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Email</label>
                  <input
                    type="email"
                    required
                    value={registerEmail}
                    onChange={(e) => setRegisterEmail(e.target.value)}
                    className="w-full px-4 py-3 rounded-xl border-2 border-gray-200 focus:border-cyan-500 focus:outline-none transition-all"
                    placeholder="your.email@example.com"
                  />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Password</label>
                  <input
                    type="password"
                    required
                    value={registerPassword}
                    onChange={(e) => setRegisterPassword(e.target.value)}
                    className="w-full px-4 py-3 rounded-xl border-2 border-gray-200 focus:border-cyan-500 focus:outline-none transition-all"
                    placeholder="••••••••"
                  />
                </div>
                <button
                  type="submit"
                  className="w-full bg-gradient-to-r from-cyan-500 to-blue-600 text-white px-6 py-3 rounded-xl font-bold shadow-lg hover:shadow-xl hover:scale-105 transition-all"
                >
                  Create Account
                </button>
              </form>
            )}
          </div>

          <p className="text-center text-sm text-gray-500 mt-6">
            CS4710/6710 Database Project • Georgia State University
          </p>
        </div>
      </div>
    );
  }

  // MAIN APP (After Login)
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-cyan-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-lg border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center shadow-lg">
              <Sparkles className="text-white h-6 w-6" />
            </div>
            <div>
              <h1 className="text-3xl font-bold bg-gradient-to-r from-cyan-600 to-blue-600 bg-clip-text text-transparent">
                VibeCheck
              </h1>
              <p className="text-sm text-gray-600">Find your perfect spot based on your mood</p>
            </div>
          </div>
          
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2 bg-white px-4 py-2 rounded-xl border border-gray-200">
              <div className="w-8 h-8 rounded-full bg-gradient-to-br from-cyan-400 to-blue-500 flex items-center justify-center">
                <User className="h-4 w-4 text-white" />
              </div>
              <span className="font-semibold text-gray-700">{currentUser?.username}</span>
            </div>
            <button
              onClick={handleLogout}
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-red-50 text-red-600 hover:bg-red-100 transition-all font-semibold"
            >
              <LogOut className="h-4 w-4" />
              Logout
            </button>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-6 py-8">
        <div className="grid lg:grid-cols-3 gap-8">
          {/* Left Sidebar - Controls */}
          <div className="lg:col-span-1 space-y-6">
            {/* Mood Selection */}
            <div className="bg-white rounded-3xl p-6 shadow-xl border border-gray-100">
              <label className="block text-sm font-semibold text-gray-700 mb-3">
                How are you feeling? 💭
              </label>
              <select
                value={moodId}
                onChange={(e) => setMoodId(e.target.value)}
                className="w-full px-4 py-3 rounded-xl border-2 border-gray-200 focus:border-cyan-500 focus:outline-none transition-all text-lg font-medium"
              >
                <option value="">Select your mood...</option>
                {moods.map(mood => (
                  <option key={mood.mood_id} value={mood.mood_id}>
                    {mood.mood_name}
                  </option>
                ))}
              </select>
              {moods.find(m => m.mood_id === parseInt(moodId)) && (
                <p className="mt-2 text-sm text-gray-600">
                  {moods.find(m => m.mood_id === parseInt(moodId)).description}
                </p>
              )}
            </div>

            {/* Preferences */}
            <div className="bg-white rounded-3xl p-6 shadow-xl border border-gray-100 space-y-6">
              <h3 className="text-lg font-bold text-gray-800">Preferences</h3>
              
              {/* Distance */}
              <div>
                <label className="flex justify-between text-sm font-semibold text-gray-700 mb-3">
                  <span>Max Distance</span>
                  <span className="text-cyan-600 text-lg">{maxDistance} miles</span>
                </label>
                <input
                  type="range"
                  min="0.5"
                  max="5"
                  step="0.5"
                  value={maxDistance}
                  onChange={(e) => setMaxDistance(e.target.value)}
                  className="w-full h-3 bg-gray-200 rounded-lg appearance-none cursor-pointer slider"
                  style={{
                    background: `linear-gradient(to right, #06b6d4 0%, #06b6d4 ${((maxDistance - 0.5) / 4.5) * 100}%, #e5e7eb ${((maxDistance - 0.5) / 4.5) * 100}%, #e5e7eb 100%)`
                  }}
                />
                <div className="flex justify-between text-xs text-gray-500 mt-1">
                  <span>0.5 mi</span>
                  <span>5 mi</span>
                </div>
              </div>

              {/* Price Level */}
              <div>
                <label className="flex justify-between text-sm font-semibold text-gray-700 mb-3">
                  <span>Max Price</span>
                  <span className="text-cyan-600 text-lg">{getPriceSymbol(priceLevel)}</span>
                </label>
                <input
                  type="range"
                  min="1"
                  max="4"
                  step="1"
                  value={priceLevel}
                  onChange={(e) => setPriceLevel(e.target.value)}
                  className="w-full h-3 bg-gray-200 rounded-lg appearance-none cursor-pointer slider"
                  style={{
                    background: `linear-gradient(to right, #06b6d4 0%, #06b6d4 ${((priceLevel - 1) / 3) * 100}%, #e5e7eb ${((priceLevel - 1) / 3) * 100}%, #e5e7eb 100%)`
                  }}
                />
                <div className="flex justify-between text-xs text-gray-500 mt-1">
                  <span>$ (Cheap)</span>
                  <span>$$$$ (Luxury)</span>
                </div>
              </div>

              {/* Safety */}
              <div>
                <label className="flex justify-between text-sm font-semibold text-gray-700 mb-3">
                  <span>Min Safety Score</span>
                  <span className="text-cyan-600 text-lg">{minSafety}/5</span>
                </label>
                <input
                  type="range"
                  min="1"
                  max="5"
                  step="1"
                  value={minSafety}
                  onChange={(e) => setMinSafety(e.target.value)}
                  className="w-full h-3 bg-gray-200 rounded-lg appearance-none cursor-pointer slider"
                  style={{
                    background: `linear-gradient(to right, #06b6d4 0%, #06b6d4 ${((minSafety - 1) / 4) * 100}%, #e5e7eb ${((minSafety - 1) / 4) * 100}%, #e5e7eb 100%)`
                  }}
                />
                <div className="flex justify-between text-xs text-gray-500 mt-1">
                  <span>1 (Any)</span>
                  <span>5 (Very Safe)</span>
                </div>
              </div>

              {/* Vibe Preference */}
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                  Vibe Preference
                </label>
                <div className="grid grid-cols-3 gap-2">
                  {['any', 'quiet', 'lively'].map(v => (
                    <button
                      key={v}
                      type="button"
                      onClick={() => setVibe(v)}
                      className={`px-3 py-2 rounded-xl text-sm font-medium transition-all ${
                        vibe === v
                          ? 'bg-gradient-to-r from-cyan-500 to-blue-500 text-white shadow-lg'
                          : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                      }`}
                    >
                      {v.charAt(0).toUpperCase() + v.slice(1)}
                    </button>
                  ))}
                </div>
              </div>

              {/* Social Setting */}
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                  Social Setting
                </label>
                <div className="grid grid-cols-3 gap-2">
                  {['any', 'solo', 'group'].map(s => (
                    <button
                      key={s}
                      type="button"
                      onClick={() => setSocial(s)}
                      className={`px-3 py-2 rounded-xl text-sm font-medium transition-all ${
                        social === s
                          ? 'bg-gradient-to-r from-cyan-500 to-blue-500 text-white shadow-lg'
                          : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                      }`}
                    >
                      {s.charAt(0).toUpperCase() + s.slice(1)}
                    </button>
                  ))}
                </div>
              </div>

              {/* Greenery Toggle */}
              <div className="flex items-center justify-between">
                <label className="text-sm font-semibold text-gray-700">
                  Prefer Outdoor/Green Spaces 🌳
                </label>
                <button
                  type="button"
                  onClick={() => setGreenery(!greenery)}
                  className={`relative w-14 h-7 rounded-full transition-all ${
                    greenery ? 'bg-gradient-to-r from-emerald-500 to-green-500' : 'bg-gray-300'
                  }`}
                >
                  <div
                    className={`absolute top-1 left-1 w-5 h-5 bg-white rounded-full shadow-lg transition-transform ${
                      greenery ? 'transform translate-x-7' : ''
                    }`}
                  />
                </button>
              </div>
            </div>

            {/* Search Button */}
            <button
              onClick={handleSearch}
              disabled={loading || !moodId}
              className="w-full bg-gradient-to-r from-cyan-500 to-blue-600 text-white px-6 py-4 rounded-2xl font-bold text-lg shadow-xl hover:shadow-2xl hover:scale-105 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? (
                <div className="flex items-center justify-center gap-2">
                  <div className="w-5 h-5 border-3 border-white border-t-transparent rounded-full animate-spin" />
                  Finding your vibe...
                </div>
              ) : (
                '✨ Find My Vibe'
              )}
            </button>
          </div>

          {/* Right Side - Recommendations */}
          <div className="lg:col-span-2">
            {!results && !loading && (
              <div className="bg-white rounded-3xl p-12 text-center shadow-xl border border-gray-100">
                <div className="text-6xl mb-4">🎯</div>
                <h3 className="text-2xl font-bold text-gray-800 mb-2">
                  Ready to find your vibe?
                </h3>
                <p className="text-gray-600">
                  Select your mood and preferences, then hit the button to discover amazing places around GSU!
                </p>
              </div>
            )}

            {loading && (
              <div className="bg-white rounded-3xl p-12 text-center shadow-xl border border-gray-100">
                <div className="flex justify-center mb-4">
                  <div className="w-16 h-16 border-4 border-cyan-500 border-t-transparent rounded-full animate-spin" />
                </div>
                <p className="text-gray-600 font-medium">Analyzing your mood and preferences...</p>
              </div>
            )}

            {results && !loading && (
              <div className="space-y-4">
                <h2 className="text-2xl font-bold text-gray-800 mb-4">
                  🎉 {results.result_count} Perfect Matches
                </h2>
                
                <div className="space-y-4">
                  {results.recommendations.map((rec) => (
                    <div
                      key={rec.place_id}
                      className="bg-white rounded-2xl p-6 shadow-lg hover:shadow-2xl transition-all border border-gray-100 hover:border-cyan-200 group"
                    >
                      <div className="flex items-start gap-4">
                        {/* Rank Badge */}
                        <div className="flex-shrink-0 w-16 h-16 rounded-2xl bg-gradient-to-br from-emerald-500 to-teal-600 flex items-center justify-center shadow-lg">
                          <span className="text-2xl font-bold text-white">#{rec.rank}</span>
                        </div>

                        <div className="flex-1 min-w-0">
                          <div className="flex items-start justify-between gap-4">
                            <div>
                              <h3 className="text-xl font-bold text-gray-900 group-hover:text-cyan-600 transition-colors">
                                {rec.name}
                              </h3>
                              <p className="text-sm text-gray-600 mt-1">
                                {rec.category_name}
                              </p>
                            </div>
                            <div className="text-right">
                              <div className="text-2xl font-bold text-cyan-600">
                                {rec.score.toFixed(1)}
                              </div>
                              <div className="text-xs text-gray-500">score</div>
                            </div>
                          </div>

                          {/* Details */}
                          <div className="flex flex-wrap gap-2 mt-4">
                            <span className="inline-flex items-center gap-1 px-3 py-1 bg-blue-50 text-blue-700 rounded-full text-sm font-medium">
                              📍 {rec.distance_from_gsu} mi
                            </span>
                            <span className="inline-flex items-center gap-1 px-3 py-1 bg-green-50 text-green-700 rounded-full text-sm font-medium">
                              💰 {getPriceSymbol(rec.price_level)}
                            </span>
                            <span className="inline-flex items-center gap-1 px-3 py-1 bg-purple-50 text-purple-700 rounded-full text-sm font-medium">
                              {rec.vibe === 'quiet' ? '🤫' : '🎉'} {rec.vibe}
                            </span>
                            <span className="inline-flex items-center gap-1 px-3 py-1 bg-orange-50 text-orange-700 rounded-full text-sm font-medium">
                              🛡️ {rec.safety_score}/5 safety
                            </span>
                            {rec.greenery_score >= 3 && (
                              <span className="inline-flex items-center gap-1 px-3 py-1 bg-emerald-50 text-emerald-700 rounded-full text-sm font-medium">
                                🌳 {rec.greenery_score}/5 greenery
                              </span>
                            )}
                          </div>

                          {/* Explanation */}
                          <div className="mt-4 p-3 bg-gradient-to-r from-cyan-50 to-blue-50 rounded-xl border border-cyan-100">
                            <p className="text-sm text-gray-700 leading-relaxed">
                              💡 {rec.explanation}
                            </p>
                          </div>

                          {/* Address */}
                          {rec.address && (
                            <p className="text-xs text-gray-500 mt-3">
                              📮 {rec.address}
                            </p>
                          )}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

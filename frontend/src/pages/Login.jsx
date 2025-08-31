import React from 'react';
import { Instagram, Zap } from 'lucide-react';

function Login() {
  const handleInstagramLogin = () => {
    window.location.href = 'http://localhost:8000/auth/login';
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900">
      <div className="card max-w-md w-full mx-4">
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-3 mb-4">
            <div className="p-3 bg-gradient-to-r from-purple-500 to-pink-500 rounded-full">
              <Zap className="w-8 h-8 text-white" />
            </div>
            <h1 className="text-2xl font-bold text-white">SocialPulse</h1>
          </div>
          <p className="text-gray-300">
            Manage and schedule your Instagram content with ease
          </p>
        </div>

        <div className="space-y-4">
          <button
            onClick={handleInstagramLogin}
            className="w-full btn btn-primary flex items-center justify-center gap-3 py-4"
          >
            <Instagram className="w-5 h-5" />
            Continue with Instagram
          </button>
          
          <p className="text-sm text-gray-400 text-center">
            Connect your Instagram account to start managing your content
          </p>
        </div>

        <div className="mt-8 pt-6 border-t border-gray-700">
          <div className="grid grid-cols-3 gap-4 text-center">
            <div>
              <div className="text-accent-primary font-semibold">Upload</div>
              <div className="text-xs text-gray-400">Media files</div>
            </div>
            <div>
              <div className="text-accent-primary font-semibold">Schedule</div>
              <div className="text-xs text-gray-400">Publishing</div>
            </div>
            <div>
              <div className="text-accent-primary font-semibold">Track</div>
              <div className="text-xs text-gray-400">Performance</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Login;

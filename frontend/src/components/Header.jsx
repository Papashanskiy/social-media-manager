import React from 'react';
import { Zap, User, LogOut } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

function Header({ user }) {
  const { logout } = useAuth();

  return (
    <header className="header">
      <div className="container">
        <div className="header-content">
          <div className="logo">
            <div className="p-2 bg-gradient-to-r from-purple-500 to-pink-500 rounded-lg">
              <Zap className="w-6 h-6 text-white" />
            </div>
            <span>SocialPulse</span>
          </div>
          
          {user && (
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-3">
                <User className="w-5 h-5 text-gray-400" />
                <span className="text-sm font-medium">@{user.username}</span>
              </div>
              <button
                onClick={logout}
                className="btn btn-secondary btn-small"
              >
                <LogOut className="w-4 h-4" />
                Logout
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}

export default Header;

import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import toast from 'react-hot-toast';
import Header from '../components/Header';
import UploadSection from '../components/UploadSection';
import PublishedPosts from '../components/PublishedPosts';
import ErrorsSection from '../components/ErrorsSection';
import ActivityLog from '../components/ActivityLog';
import { authAPI, mediaAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';

function Dashboard() {
  const { setUser } = useAuth();
  const [activeTab, setActiveTab] = useState('upload');

  // Fetch current user
  const { data: userData } = useQuery({
    queryKey: ['currentUser'],
    queryFn: () => authAPI.getCurrentUser().then(res => res.data),
    onSuccess: (data) => setUser(data),
    onError: () => toast.error('Failed to load user data'),
  });

  // Fetch published posts
  const { data: publishedData, refetch: refetchPublished } = useQuery({
    queryKey: ['publishedPosts'],
    queryFn: () => mediaAPI.getPublished().then(res => res.data),
    onError: () => toast.error('Failed to load published posts'),
  });

  // Fetch errors
  const { data: errorsData, refetch: refetchErrors } = useQuery({
    queryKey: ['errors'],
    queryFn: () => mediaAPI.getErrors().then(res => res.data),
    onError: () => toast.error('Failed to load errors'),
  });

  // Fetch activity log
  const { data: activitiesData, refetch: refetchActivities } = useQuery({
    queryKey: ['activities'],
    queryFn: () => mediaAPI.getActivities().then(res => res.data),
    onError: () => toast.error('Failed to load activity log'),
  });

  const refetchAll = () => {
    refetchPublished();
    refetchErrors();
    refetchActivities();
  };

  return (
    <div className="min-h-screen bg-primary">
      <Header user={userData} />
      
      <div className="container">
        {/* Tab Navigation */}
        <div className="flex space-x-1 mb-6 bg-secondary rounded-lg p-1">
          {[
            { id: 'upload', label: 'Upload & Publish' },
            { id: 'published', label: 'Published Posts' },
            { id: 'errors', label: 'Errors' },
            { id: 'activity', label: 'Activity Log' },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`px-4 py-2 rounded-md font-medium transition-colors ${
                activeTab === tab.id
                  ? 'bg-accent-primary text-white'
                  : 'text-gray-400 hover:text-white hover:bg-tertiary'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Tab Content */}
        {activeTab === 'upload' && (
          <UploadSection onSuccess={refetchAll} />
        )}
        
        {activeTab === 'published' && (
          <PublishedPosts data={publishedData?.published_posts || []} />
        )}
        
        {activeTab === 'errors' && (
          <ErrorsSection 
            data={errorsData?.errors || []} 
            onRetry={refetchAll}
          />
        )}
        
        {activeTab === 'activity' && (
          <ActivityLog data={activitiesData?.activities || []} />
        )}
      </div>
    </div>
  );
}

export default Dashboard;

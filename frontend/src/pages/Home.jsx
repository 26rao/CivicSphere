import { useState, useCallback } from 'react';
import Navbar from '../components/Navbar';
import HeroSection from '../components/HeroSection';
import DashboardSection from '../components/DashboardSection';
import ComplaintForm from '../components/ComplaintForm';
import FeaturesSection from '../components/FeaturesSection';
import AnalyticsSection from '../components/AnalyticsSection';
import ChatbotSection from '../components/ChatbotSection';
import Footer from '../components/Footer';

export default function Home() {
  const [dashboardTick, setDashboardTick] = useState(0);
  const refreshDashboard = useCallback(() => {
    setDashboardTick((t) => t + 1);
  }, []);

  return (
    <div className="min-h-screen">
      <Navbar />
      <HeroSection />
      <DashboardSection refreshTrigger={dashboardTick} />
      <ComplaintForm onComplaintCreated={refreshDashboard} />
      <FeaturesSection />
      <AnalyticsSection />
      <ChatbotSection />
      <Footer />
    </div>
  );
}

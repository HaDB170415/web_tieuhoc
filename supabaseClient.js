// ====================================================================
// SUPABASE CLIENT INITIALIZATION FOR FRONTEND
// ====================================================================

const SUPABASE_CONFIG = {
  url: 'https://fmkwkjzpmvvdaahhangb.supabase.co',
  anonKey: 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImZta3dranpwbXZ2ZGFhaGhhbmdiIiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODYwMjM5ODYsImV4cCI6MjEwMTU5OTk4Nn0.hvkcM3et80Lx_CTNJofE0_pJ-8AdIU2zDJEJ_u9nkBQ'
};

// Global Supabase Instance
let supabaseClient = null;

function initSupabaseClient() {
  if (window.supabase && typeof window.supabase.createClient === 'function') {
    try {
      supabaseClient = window.supabase.createClient(SUPABASE_CONFIG.url, SUPABASE_CONFIG.anonKey);
      window.supabaseClient = supabaseClient;
      console.log('✅ Supabase Client initialized successfully:', SUPABASE_CONFIG.url);
    } catch (err) {
      console.error('❌ Failed to initialize Supabase Client:', err);
    }
  } else {
    console.warn('⚠️ Supabase JS SDK not loaded yet. Will initialize when ready.');
  }
}

// Auto init on load
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initSupabaseClient);
} else {
  initSupabaseClient();
}

-- Run this once in your Supabase SQL Editor
-- Dashboard → SQL Editor → New query → paste → Run

ALTER TABLE job_applications ENABLE ROW LEVEL SECURITY;
ALTER TABLE company_research ENABLE ROW LEVEL SECURITY;
ALTER TABLE preference_decisions ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_preferences ENABLE ROW LEVEL SECURITY;

CREATE POLICY "service_role_all" ON job_applications
    FOR ALL TO service_role USING (true) WITH CHECK (true);

CREATE POLICY "service_role_all" ON company_research
    FOR ALL TO service_role USING (true) WITH CHECK (true);

CREATE POLICY "service_role_all" ON preference_decisions
    FOR ALL TO service_role USING (true) WITH CHECK (true);

CREATE POLICY "service_role_all" ON user_preferences
    FOR ALL TO service_role USING (true) WITH CHECK (true);

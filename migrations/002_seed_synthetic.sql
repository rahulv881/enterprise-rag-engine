BEGIN;
SELECT set_config('app.tenant_id','tenant-a',true);
INSERT INTO rag.documents VALUES ('tenant-a','policy-a','Demo policy','synthetic://policy-a') ON CONFLICT DO NOTHING;
INSERT INTO rag.chunks (tenant_id,chunk_id,document_id,body) VALUES ('tenant-a','retention','policy-a','Demo retention period is 30 days.'),('tenant-a','support','policy-a','Demo support SLA is 4 business hours.') ON CONFLICT DO NOTHING;
SELECT set_config('app.tenant_id','tenant-b',true);
INSERT INTO rag.documents VALUES ('tenant-b','policy-b','Demo private policy','synthetic://policy-b') ON CONFLICT DO NOTHING;
INSERT INTO rag.chunks (tenant_id,chunk_id,document_id,body) VALUES ('tenant-b','limit','policy-b','Synthetic confidential limit is 42.') ON CONFLICT DO NOTHING;
COMMIT;

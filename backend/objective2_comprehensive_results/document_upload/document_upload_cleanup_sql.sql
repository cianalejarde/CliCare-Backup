
    -- Clean up document upload test data
    DELETE FROM lab_result_uploads WHERE lab_request_id IN (
        SELECT request_id FROM lab_requests WHERE patient_id IN (
            SELECT id FROM outpatient WHERE name LIKE '%Upload Test Patient%'
        )
    );
    
    DELETE FROM lab_requests WHERE patient_id IN (
        SELECT id FROM outpatient WHERE name LIKE '%Upload Test Patient%'
    );
    
    DELETE FROM queue WHERE visit_id IN (
        SELECT visit_id FROM visit WHERE patient_id IN (
            SELECT id FROM outpatient WHERE name LIKE '%Upload Test Patient%'
        )
    );
    
    DELETE FROM visit WHERE patient_id IN (
        SELECT id FROM outpatient WHERE name LIKE '%Upload Test Patient%'
    );
    
    DELETE FROM emergency_contact WHERE patient_id IN (
        SELECT id FROM outpatient WHERE name LIKE '%Upload Test Patient%'
    );
    
    DELETE FROM outpatient WHERE name LIKE '%Upload Test Patient%';
    
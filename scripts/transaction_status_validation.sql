SELECT
    COUNT(*) AS total_rows,

    COUNT(*) FILTER (
        WHERE status = 'loaded'
    ) AS loaded,

    COUNT(*) FILTER (
        WHERE status = 'loaded_with_correction'
    ) AS loaded_with_correction,

    COUNT(*) FILTER (
        WHERE status = 'set_aside'
    ) AS set_aside,

    COUNT(*) FILTER (
        WHERE status IS NULL
           OR TRIM(status) = ''
           OR status NOT IN (
               'loaded',
               'loaded_with_correction',
               'set_aside'
           )
    ) AS invalid_statuses,

    COUNT(*) FILTER (
        WHERE status = 'set_aside'
          AND (
              status_reason IS NULL
              OR TRIM(status_reason) = ''
          )
    ) AS set_aside_without_reason

FROM raw_transactions;
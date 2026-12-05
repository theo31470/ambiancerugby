-- Allume les tâches planifiées une fois la bascule faite (lancé par migrer.sh taches).
-- Les tâches lourdes (feuilles, notes, effectifs horaires, rattrapages) restent éteintes : on les rallume une par une.
select cron.alter_job(jobid, active := true) from cron.job
where jobname in ('as-live', 'as-daily', 'clubs-depuis-matchs', 'effectifs-lnr', 'fusion-doublons-surs',
                  'grades-supporters', 'normes-postes', 'rappels-renouvellement', 'simulations-quotidiennes', 'purge-journal-cron');
select jobname, schedule, active from cron.job order by active desc, jobname;

"""Synthetic educational cases inspired by everyday biomedical engineering problems."""
CASES = [
('Why does a smartwatch report an erratic heart rate while jogging?', 'Medical Sensors', 'A wearable reports sudden heart-rate spikes during exercise despite stable readings at rest. Investigate motion artifacts using recorded PPG and accelerometer signals, without interpreting the readings as a diagnosis.', [
'Use adaptive filtering with accelerometer reference signals to suppress motion artifacts in wrist PPG.',
'Apply adaptive filtering with accelerometer data to reduce motion artifacts in wrist PPG.',
'Use signal quality gating to exclude unreliable motion-contaminated PPG windows.',
'Apply signal quality gating to reject unreliable PPG windows during motion.',
'Use adaptive filtering with an accelerometer reference to cancel motion interference in PPG.',
'Use signal quality gating to flag poor-quality PPG windows instead of reporting unreliable estimates.',
'Do not use adaptive filtering when the motion reference is uncorrelated with the artifact; compare signal quality gating.'],
'Use adaptive filtering with synchronized accelerometer data as a baseline. Use signal quality gating for unreliable windows. Compare heart-rate error and retained coverage against a synchronized reference on recorded exercise data.', 'Wrist PPG and accelerometer', 'Heart-rate error, retained coverage', 'Artifact mitigation and evaluation'),
('Why does a hospital pulse oximeter show unstable readings during movement?', 'Biomedical Instrumentation', 'During a simulated patient-monitoring exercise, the optical waveform becomes unstable when the sensor moves. Design a bench evaluation using a pulse-oximeter simulator and recorded optical waveforms. Do not alter clinical alarm settings or use the prototype for patient care.', [
'Use signal quality gating to flag motion-corrupted optical waveform segments.',
'Apply signal quality gating to identify unreliable optical waveform segments during motion.',
'Use mechanical stabilization of the sensor fixture to reduce movement on the bench.',
'Apply mechanical stabilization of the sensor fixture to reduce movement artifacts during bench tests.',
'Use signal quality gating to reject unreliable optical waveform windows.',
'Use mechanical stabilization of the sensor fixture and compare repeatable bench recordings.',
'Do not use signal quality gating as the only mitigation; evaluate mechanical stabilization and retain an explicit unavailable-reading status.'],
'Use signal quality gating as an analytical baseline and use mechanical stabilization in a bench fixture. Compare artifact rate and unavailable-reading duration against simulator reference outputs. This is not a clinical device modification.', 'Optical sensor bench simulator', 'Artifact rate, unavailable-reading duration', 'Bench troubleshooting and validation'),
('Why does a wearable rehabilitation sensor miscount walking steps?', 'Healthcare Technology', 'A prototype ankle-mounted rehabilitation sensor counts extra steps during turning and misses slow steps. Develop a step-counting algorithm using recorded inertial signals and manually annotated video as reference. Do not use the prototype to make treatment decisions.', [
'Use adaptive thresholding of acceleration peaks to count steps across different walking speeds.',
'Apply adaptive thresholding of acceleration peaks for step counting at varying walking speeds.',
'Use a refractory interval to suppress repeated detections within a single step.',
'Apply a refractory interval to prevent duplicate step detections from acceleration peaks.',
'Use adaptive thresholding to identify acceleration peaks during slow walking and turning.',
'Use a refractory interval to reduce duplicate detections in noisy step-counting signals.',
'Do not use adaptive thresholding alone during turning; evaluate orientation-aware features and annotated recordings.'],
'Use adaptive thresholding as a baseline and use a refractory interval to suppress duplicate detections. Compare against manually annotated recordings across slow walking and turns; report count error and missed steps.', 'Ankle-mounted inertial sensor', 'Step-count error, missed steps', 'Algorithm comparison and evaluation')]

% This script aims to make 4 graphs based off of data from
% our audio reaction time csv file.

%The process is as follows:
%1) Read the CSV file
%2) Assign each column into specific variables
%3) Create the 4 histogram plots: RT histogram
% Sleep histogram, male/female histogram, and athletic histogram

% Read the CSV file
data = readtable('Audiodata.csv');

% Extract columns
avgRT = data{:,1};           % Column 1: Average reaction time (ms)
predictedRT = data{:,2};     % Column 2: Predicted reaction time (ms)
sleep = data{:,3};           % Column 3: Over 6 hrs sleep (Y/N)
sex = data{:,4};             % Column 4: Sex (M/F)
athletic = data{:,5};        % Column 5: Athletic (Y/N)

% Plot 1: Histogram of all participant reaction times (RT)
%for all these histograms, we will have the X-axis as RT and the Y axis as
%Frequency (of participants)
figure;
histogram(avgRT, 'FaceColor', [0.3 0.5 0.8]);
xlabel('Reaction Time (ms)');
ylabel('Frequency');
title('Distribution of Audio Reaction Times');
grid on;
%Plot 2: Histogram - Sleep (Over 6hrs vs Under 6hrs)
figure;
%create two types, one for people who have over 6hrs and under 6hrs of
%sleep
sleepY = avgRT(strcmp(sleep, 'Y'));
sleepN = avgRT(strcmp(sleep, 'N'));

edges = 100:50:550;
histogram(sleepY, edges, 'FaceColor', 'b', 'FaceAlpha', 0.5);
hold on;
histogram(sleepN, edges, 'FaceColor', 'r', 'FaceAlpha', 0.5);
xlabel('Reaction Time (ms)');
ylabel('Frequency');
title('Reaction Times: Over 6hrs Sleep vs Under 6hrs Sleep');
legend('Over 6hrs Sleep', 'Under 6hrs Sleep');
grid on;
hold off;

%Plot 3: Histogram - Male vs Female

%%create two types, one for participants who are male vs female
figure;
maleRT = avgRT(strcmp(sex, 'M'));
femaleRT = avgRT(strcmp(sex, 'F'));

histogram(maleRT, edges, 'FaceColor', 'b', 'FaceAlpha', 0.5);
hold on;
histogram(femaleRT, edges, 'FaceColor', 'r', 'FaceAlpha', 0.5);
xlabel('Reaction Time (ms)');
ylabel('Frequency');
title('Reaction Times: Male vs Female');
legend('Male', 'Female');
grid on;
hold off;

%Plot 4: Histogram - Athletic vs Non-Athletic
figure;
athY = avgRT(strcmp(athletic, 'Y'));
athN = avgRT(strcmp(athletic, 'N'));

histogram(athY, edges, 'FaceColor', 'b', 'FaceAlpha', 0.5);
hold on;
histogram(athN, edges, 'FaceColor', 'r', 'FaceAlpha', 0.5);
xlabel('Reaction Time (ms)');
ylabel('Frequency');
title('Reaction Times: Athletic vs Non-Athletic');
legend('Athletic', 'Non-Athletic');
grid on;
hold off;
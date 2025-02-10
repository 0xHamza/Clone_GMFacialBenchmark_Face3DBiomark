%% EDMA Analysis Script
% This script processes landmark data from two groups, scales them, computes
% Euclidean Distance Matrix Analysis (EDMA), performs Monte Carlo simulations,
% and visualizes differences.

clear all; close all; clc

%% Load Data
file_group1 = "group1.xlsx";
file_group2 = "group2.xlsx";

[X, Y, Z, files, ID_groups] = readExcelAndExtractLandmarks(file_group1, file_group2);

%% EDMA
% Translation and scale normalization
[edma_x, edma_y, edma_z] = Scaling(X, Y, Z);

% Compute pairwise distances
[FM, id_ij] = FM_creator(edma_x, edma_y, edma_z);

% Monte Carlo simulations
[FDM_1vs2_boot, h_1vs2, CI_idx , mean_dist_1] = Montecarlo(FM, ID_groups, 0.1, 2000);

% Plot differences
m = [102,147;123,147;213,147;242,147;273,147;308,147;148,100;161,69;152,39;
     150,194;158,226;152,254;220,104;239,126;239,170;220,190;288,85;270,124;
     270,172;286,206;350,147];
plot_Sdistances(m(:,1),m(:,2),id_ij,h_1vs2);
plot_diferences(m(:,1),m(:,2),FDM_1vs2_boot,CI_idx,h_1vs2,id_ij,mean_dist_1);

%% Function Definitions

function [X, Y, Z, files, ID_groups] = readExcelAndExtractLandmarks(file_group1, file_group2)
    % Reads landmark data from two Excel files and merges them into a single dataset.
    [X1, Y1, Z1, files1] = extractDataFile(file_group1);
    [X2, Y2, Z2, files2] = extractDataFile(file_group2);

    X = [X1; X2];
    Y = [Y1; Y2];
    Z = [Z1; Z2];
    files = [files1; files2];
    ID_groups = [zeros(size(files1,1),1); ones(size(files2,1),1)];
end

function [X, Y, Z, files] = extractDataFile(filePath)
    % Reads Excel file and extracts landmark coordinates and filenames.
    [~, ~, rawData] = xlsread(filePath);
    fileColumnIndex = find(strcmp(rawData(1, :), 'file'));
    if isempty(fileColumnIndex), error('Column "file" not found.'); end
    files = rawData(2:end, fileColumnIndex);
    landmarkData = rawData(2:end, fileColumnIndex+1:end);
    numLandmarks = size(landmarkData, 2) / 3;
    if numLandmarks < 1, error('ERROR: No landmarks found.'); end
    X = cell2mat(landmarkData(:, 1:3:end));
    Y = cell2mat(landmarkData(:, 2:3:end));
    Z = cell2mat(landmarkData(:, 3:3:end));
end

function [pc_x, pc_y, pc_z] = Scaling(x, y, z)
    % Normalizes landmarks by centroid size.
    C = [mean(x,2), mean(y,2), mean(z,2)];
    CS = sqrt(sum((x - C(:,1)).^2 + (y - C(:,2)).^2 + (z - C(:,3)).^2, 2));
    pc_x = (x - C(:,1)) ./ CS;
    pc_y = (y - C(:,2)) ./ CS;
    pc_z = (z - C(:,3)) ./ CS;
end

function [FM, id_ij] = FM_creator(x, y, z)
    % Computes pairwise Euclidean distances between landmarks.
    numLandmarks = size(x,2);
    numSamples = size(x,1);
    FM = zeros(sum(1:numLandmarks-1), numSamples);
    id_ij = [];
    k = 1;
    for i = 1:numLandmarks
        for j = i+1:numLandmarks
            FM(k,:) = sqrt(sum((x(:,i)-x(:,j)).^2 + (y(:,i)-y(:,j)).^2 + (z(:,i)-z(:,j)).^2, 2));
            id_ij = [id_ij; i, j];
            k = k+1;
        end
    end
end

function [FDM_1vs2_boot, h_1vs2, CI_idx, mean_dist_1] = Montecarlo(FM, IDX, alpha, num_boot)
    % Performs Monte Carlo resampling for group comparison.
    idx_1 = IDX == 0;
    idx_2 = IDX == 1;
    mean_dist_1 = mean(FM(:,idx_1), 2);
    mean_dist_2 = mean(FM(:,idx_2), 2);
    cov_1 = cov(FM(:,idx_1)');
    cov_2 = cov(FM(:,idx_2)');
    mean_dist_1_boot = mean(mvnrnd(mean_dist_1, cov_1, num_boot));
    mean_dist_2_boot = mean(mvnrnd(mean_dist_2, cov_2, num_boot));
    FDM_1vs2_boot = sort(mean_dist_1_boot - mean_dist_2_boot);
    CI_idx = floor([num_boot*(alpha/2), num_boot*(1-(alpha/2))]);
    h_1vs2 = (FDM_1vs2_boot(CI_idx(1),:) <= 0) & (FDM_1vs2_boot(CI_idx(2),:) >= 0);
end

function plot_Sdistances(x, y, id_ij, h_1vs2)
    % Visualizes significant differences in distances between groups.
    figure; hold on;
    plot(x, y, 'ks', 'LineWidth', 1, 'MarkerSize', 5, 'MarkerFaceColor', 'k');
    plot([x(id_ij(~h_1vs2,1))'; x(id_ij(~h_1vs2,2))'], [y(id_ij(~h_1vs2,1))'; y(id_ij(~h_1vs2,2))'], 'm');
    plot([x(id_ij(h_1vs2,1))'; x(id_ij(h_1vs2,2))'], [y(id_ij(h_1vs2,1))'; y(id_ij(h_1vs2,2))'], 'g');
    title('Significant Distance Differences');
    hold off;
end

function plot_diferences(x, y, FDM_1vs2_boot, CI_idx, h_1vs2, id_ij, mean_dist_1)
    % Plots differences in distances between groups.
    figure; hold on;
    plot(x, y, 'ks', 'LineWidth', 1, 'MarkerSize', 5, 'MarkerFaceColor', 'k');
    plot([x(id_ij(~h_1vs2,1))'; x(id_ij(~h_1vs2,2))'], [y(id_ij(~h_1vs2,1))'; y(id_ij(~h_1vs2,2))'], 'm');
    plot([x(id_ij(h_1vs2,1))'; x(id_ij(h_1vs2,2))'], [y(id_ij(h_1vs2,1))'; y(id_ij(h_1vs2,2))'], 'g');
    title('EDMA Differences Visualization');
    hold off;
end

clear all; close all; clc

% Load landmark files for two groups
file_group1 = "file1.xlsx"; % First group
file_group2 = "file2.xlsx"; % Second group

% Load Data
[X, Y, Z, files, ID_groups] = readExcelAndExtractLandmarks(file_group1, file_group2);

%% Generalized Procrustes Analysis (GPA)
% Translation & Scaling
[pc_x, pc_y, pc_z] = Scaling(X, Y, Z);

% Rotation
[pc_x_r, pc_y_r, pc_z_r] = Rotation(pc_x, pc_y, pc_z);

% Projection over tangent plane
PC_T = Procrustes(pc_x, pc_y, pc_z, pc_x_r, pc_y_r, pc_z_r);

% Principal Component Analysis (PCA)
[~, PC, ~] = pca(PC_T);
pc_pca2 = PC(:, 1:2);
updatePCA(pc_pca2, files, ID_groups);

% Compute intersection over union (IoU) between groups
c1 = pc_pca2(ID_groups == 0, :);
c2 = pc_pca2(ID_groups == 1, :);
IoU = Compute_ConvexHull_IntersectionOverUnion(c1, c2, 'Test');

%% Functions

% Function to read and extract landmark data from Excel files
function [X, Y, Z, files, ID_groups] = readExcelAndExtractLandmarks(file_group1, file_group2)
    [X1, Y1, Z1, files1] = extractDataFile(file_group1);
    [X2, Y2, Z2, files2] = extractDataFile(file_group2);

    X = [X1; X2];
    Y = [Y1; Y2];
    Z = [Z1; Z2];
    files = [files1; files2];
    ID_groups = [zeros(size(files1, 1), 1); ones(size(files2, 1), 1)];
end

% Function to read and extract XYZ landmark coordinates from Excel
function [X, Y, Z, files] = extractDataFile(filePath)
    [~, ~, rawData] = xlsread(filePath);
    fileColumnIndex = find(strcmp(rawData(1, :), 'file'));

    if isempty(fileColumnIndex)
        error('Column with header "file" not found.');
        return;
    end

    files = rawData(2:end, fileColumnIndex);
    landmarkData = rawData(2:end, fileColumnIndex + 1:end);
    numLandmarks = size(landmarkData, 2) / 3;

    if numLandmarks < 1
        error('Invalid number of landmarks');
        return;
    end

    X = cell2mat(landmarkData(:, 1:3:end));
    Y = cell2mat(landmarkData(:, 2:3:end));
    Z = cell2mat(landmarkData(:, 3:3:end));
end

% Function for Scaling to centroid size
function [pc_x, pc_y, pc_z] = Scaling(x, y, z)
    num_point = size(x, 2);
    C = mean(cat(3, x, y, z), 3);
    CS = sqrt(sum((x - C(:, 1)).^2 + (y - C(:, 2)).^2 + (z - C(:, 3)).^2, 2));
    pc_x = (x - C(:, 1)) ./ CS;
    pc_y = (y - C(:, 2)) ./ CS;
    pc_z = (z - C(:, 3)) ./ CS;
end

% Function for Rotation to a common orientation
function [pc_x_r, pc_y_r, pc_z_r] = Rotation(pc_x, pc_y, pc_z)
    num_point = size(pc_x, 2);
    num_samples = size(pc_x, 1);
    a = (-5:1:5) * (pi / 180);
    pc_x_r = zeros(num_samples, num_point, length(a), length(a), length(a));
    pc_y_r = zeros(num_samples, num_point, length(a), length(a), length(a));
    pc_z_r = zeros(num_samples, num_point, length(a), length(a), length(a));

    for a1 = 1:length(a)
        R1 = [cos(a(a1)) -sin(a(a1)) 0; sin(a(a1)) cos(a(a1)) 0; 0 0 1];
        for a2 = 1:length(a)
            R2 = [cos(a(a2)) 0 sin(a(a2)); 0 1 0; -sin(a(a2)) 0 cos(a(a2))];
            for a3 = 1:length(a)
                R3 = [1 0 0; 0 cos(a(a3)) -sin(a(a3)); 0 sin(a(a3)) cos(a(a3))];
                for p = 1:num_samples
                    pcr = R1 * R2 * R3 * [pc_x(p, :); pc_y(p, :); pc_z(p, :)];
                    pc_x_r(p, :, a1, a2, a3) = pcr(1, :);
                    pc_y_r(p, :, a1, a2, a3) = pcr(2, :);
                    pc_z_r(p, :, a1, a2, a3) = pcr(3, :);
                end
            end
        end
    end
end

% Function for Procrustes analysis
function PC_T = Procrustes(pc_x, pc_y, pc_z, pc_x_r, pc_y_r, pc_z_r)
    num_point = size(pc_x, 2);
    num_samples = size(pc_x, 1);
    mean_shape = mean(cat(3, pc_x, pc_y, pc_z), 3);
    mean_shape_C = mean(mean_shape);
    mean_shape_CS = sqrt(sum((mean_shape - mean_shape_C).^2, 2));
    PC_T = (mean_shape - mean_shape_C) ./ mean_shape_CS;
end

% Function to visualize PCA results
function updatePCA(pc_pca, SampleNames, IDX)
    figure;
    hold on;
    scatter(pc_pca(IDX == 0, 1), pc_pca(IDX == 0, 2), 'bo', 'filled');
    scatter(pc_pca(IDX == 1, 1), pc_pca(IDX == 1, 2), 'ro', 'filled');
    text(pc_pca(:, 1), pc_pca(:, 2), SampleNames, 'FontSize', 8);
    xlabel('PC1'); ylabel('PC2'); grid on;
    hold off;
end

% Function to compute convex hull intersection over union
function IoU = Compute_ConvexHull_IntersectionOverUnion(c1, c2, exp)
    [convex_hull_c1, area_c1] = convhull(c1(:, 1), c1(:, 2));
    [convex_hull_c2, area_c2] = convhull(c2(:, 1), c2(:, 2));
    plot(c1(convex_hull_c1, 1), c1(convex_hull_c1, 2), 'b-');
    hold on;
    plot(c2(convex_hull_c2, 1), c2(convex_hull_c2, 2), 'r-');
    IoU = area_c1 / (area_c1 + area_c2);
    title([exp, ' (IoU ratio = ', num2str(IoU), ')']);
    hold off;
end

@echo off
rem Strata engine 0.1.74 (v0.2.26 source) + Niko1221/Strata#7896 (IQ2_XXS/IQ2_XS/IQ2_S expert downs), q4_lite, sm_89 only.
rem Configure arguments as tools/packaging/build_cuda_windows.py (cuda13 variant), on CUDA 13.2, without the Hy4 part (CUDA 13.2 needs /Zc:preprocessor there).
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
set CU=C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v13.2
cmake -G Ninja -S "%~dp0engine" -B "%~dp0out" -DCMAKE_BUILD_TYPE=Release -DSTRATA_ENABLE_CUDA=ON -DSTRATA_BUILD_TESTS=OFF -DSTRATA_NATIVE_EXPERTS=ON -DSTRATA_PORTABLE=ON -DSTRATA_BUILD_HY4_FLASH=OFF -DCMAKE_CUDA_ARCHITECTURES=89-real "-DCMAKE_CUDA_COMPILER=%CU%/bin/nvcc.exe" "-DCUDAToolkit_ROOT=%CU%" -DSTRATA_GEOMETRY=q4_lite || exit /b 1
cmake --build "%~dp0out" -j 4 --target strata || exit /b 1
"%~dp0out\strata.exe" --geometry

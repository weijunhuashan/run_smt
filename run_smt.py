#!/usr/bin/env python3
import os
import argparse
import subprocess
import shutil

def run_command(cmd):
    """封装系统命令调用，实时打印输出"""
    print(f"\n[执行命令]: {' '.join(cmd)}")
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.returncode != 0:
        print(f"[错误] 命令执行失败！\n标准错误输出:\n{result.stderr}")
        return False
    return True

def main():
    parser = argparse.ArgumentParser(
        description="针对最新显式传参版 SMT Tool (ekaden/smt) 的官方原生 Python 流水线",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument('-i', '--input', required=True, help='预处理后的 DWI NIfTI 文件 (.nii.gz)')
    parser.add_argument('-b', '--bval', required=True, help='FSL bval 文件路径')
    parser.add_argument('-r', '--bvec', required=True, help='FSL bvec 文件路径')
    parser.add_argument('-m', '--mask', required=True, help='Brain Mask 脑掩膜')
    parser.add_argument('-o', '--output_dir', default='./smt_latest_outputs', help='结果输出目录')
    
    args = parser.parse_args()
    os.makedirs(args.output_dir, exist_ok=True)

    # 1. 验证系统路径中是否存在官方工具
    required_tools = ['fitmicrodt', 'fitmcmicro']
    for tool in required_tools:
        if not shutil.which(tool):
            print(f"\n[✗] 错误: 未在系统 PATH 中找到最新版官方工具 '{tool}'。")
            print("请确认您配置了环境变量：export PATH=$PATH:/path/to/smt/build/bin")
            return

    # 转换为绝对路径，防止相对路径在部分底层执行时失效
    abs_input = os.path.abspath(args.input)
    abs_bval = os.path.abspath(args.bval)
    abs_bvec = os.path.abspath(args.bvec)
    abs_mask = os.path.abspath(args.mask)

    # =========================================================================
    # 步骤 1: 运行 fitmicrodt (经典 SMT 一期模型) -> 提取微观各项异性
    # =========================================================================
    print("\n" + "="*70)
    print("[1/2] 开始运行 fitmicrodt 拟合微观张量模型 ...")
    out_microdt = os.path.abspath(os.path.join(args.output_dir, "microdt_{}.nii.gz"))
    
    # 采用最新官方标准的显式传参：--bvals 和 --bvecs
    cmd_microdt = [
        'fitmicrodt',
        '--bvals', abs_bval,
        '--bvecs', abs_bvec,
        '--mask', abs_mask,
        abs_input,
        out_microdt
    ]
    run_command(cmd_microdt)

    # =========================================================================
    # 步骤 2: 运行 fitmcmicro (经典 SMT 二期多室模型) -> 提取突起/轴突密度
    # =========================================================================
    print("\n" + "="*70)
    print("[2/2] 开始运行 fitmcmicro 拟合多室微观结构模型 ...")
    out_mcmicro = os.path.abspath(os.path.join(args.output_dir, "mcmicro_{}.nii.gz"))
    
    cmd_mcmicro = [
        'fitmcmicro',
        '--bvals', abs_bval,
        '--bvecs', abs_bvec,
        '--mask', abs_mask,
        abs_input,
        out_mcmicro
    ]
    run_command(cmd_mcmicro)

    print("\n" + "="*70)
    print(f"🎉 官方新版 SMT 流水线执行完毕！请检查输出目录: {os.path.abspath(args.output_dir)}")

if __name__ == "__main__":
    main()
# Third Party

- VERIFIED analyzed commit: `3ad69b20b2c38172ea24c8388354ee95eca8412a`.
- VERIFIED tracked files in subsystem: `454`.
- VERIFIED category counts: `source`=6, `third-party dependency`=448.
- INFERRED subsystem purpose: vendored dependencies.

## Directory Map

| Directory | Files | Category mix | Purpose | Confidence |
|---|---:|---|---|---|
| `msgq_repo` | 1 | source:1 | vendored msgq | INFERRED |
| `opendbc_repo` | 1 | source:1 | vendored opendbc | INFERRED |
| `panda` | 1 | source:1 | vendored Panda firmware/library | INFERRED |
| `rednose_repo` | 1 | source:1 | vendored rednose | INFERRED |
| `teleoprtc_repo` | 1 | source:1 | vendored teleoprtc | INFERRED |
| `third_party` | 448 | third-party dependency:448 | vendored dependencies | INFERRED |
| `tinygrad_repo` | 1 | source:1 | vendored tinygrad | INFERRED |

## Important Files

| File | Category | Role | Evidence | Confidence |
|---|---|---|---|---|
| `third_party/SConscript` | third-party dependency | vendored dependencies | `third_party/SConscript`:1 | VERIFIED |

## Runtime And Interface Evidence


### Interface Counts

| Interface kind | Count | Notes |
|---|---:|---|
| publishers | 0 | Full records in `AI/Omniscient/generated/*-index.json`. |
| subscribers | 0 | Full records in `AI/Omniscient/generated/*-index.json`. |
| params | 0 | Full records in `AI/Omniscient/generated/*-index.json`. |
| env | 1 | Full records in `AI/Omniscient/generated/*-index.json`. |
| imports | 100 | Full records in `AI/Omniscient/generated/*-index.json`. |
| includes | 1418 | Full records in `AI/Omniscient/generated/*-index.json`. |
| cython | 6 | Full records in `AI/Omniscient/generated/*-index.json`. |
| opencl | 0 | Full records in `AI/Omniscient/generated/*-index.json`. |
| scons | 1 | Full records in `AI/Omniscient/generated/*-index.json`. |
| models | 0 | Full records in `AI/Omniscient/generated/*-index.json`. |
| tests | 0 | Full records in `AI/Omniscient/generated/*-index.json`. |

### Environment Samples

| File | Line | Symbol/name | Confidence |
|---|---:|---|---|
| `third_party/acados/acados_template/gnsf/detect_gnsf_structure.py` | 72 | `ACADOS_INSTALL_DIR` | VERIFIED |

## File Inventory

| File | Category | Confidence |
|---|---|---|
| `msgq_repo` | source | VERIFIED |
| `opendbc_repo` | source | VERIFIED |
| `panda` | source | VERIFIED |
| `rednose_repo` | source | VERIFIED |
| `teleoprtc_repo` | source | VERIFIED |
| `third_party/.gitignore` | third-party dependency | VERIFIED |
| `third_party/SConscript` | third-party dependency | VERIFIED |
| `third_party/acados/.gitignore` | third-party dependency | VERIFIED |
| `third_party/acados/Darwin/lib/libacados.dylib` | third-party dependency | VERIFIED |
| `third_party/acados/Darwin/lib/libblasfeo.dylib` | third-party dependency | VERIFIED |
| `third_party/acados/Darwin/lib/libhpipm.dylib` | third-party dependency | VERIFIED |
| `third_party/acados/Darwin/lib/libqpOASES_e.3.1.dylib` | third-party dependency | VERIFIED |
| `third_party/acados/Darwin/lib/libqpOASES_e.dylib` | third-party dependency | VERIFIED |
| `third_party/acados/Darwin/t_renderer` | third-party dependency | VERIFIED |
| `third_party/acados/aarch64` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/.gitignore` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/__init__.py` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/acados_layout.json` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/acados_model.py` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/acados_ocp.py` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/acados_ocp_solver.py` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/acados_ocp_solver_pyx.pyx` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/acados_sim.py` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/acados_sim_layout.json` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/acados_sim_solver.py` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/acados_sim_solver_common.pxd` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/acados_sim_solver_pyx.pyx` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/acados_solver_common.pxd` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/builders.py` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/CMakeLists.in.txt` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/Makefile.in` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/acados_sim_solver.in.c` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/acados_sim_solver.in.h` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/acados_sim_solver.in.pxd` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/acados_solver.in.c` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/acados_solver.in.h` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/acados_solver.in.pxd` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/constraints.in.h` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/cost.in.h` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/main.in.c` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/main_sim.in.c` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/matlab_templates/acados_mex_create.in.c` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/matlab_templates/acados_mex_free.in.c` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/matlab_templates/acados_mex_set.in.c` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/matlab_templates/acados_mex_solve.in.c` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/matlab_templates/acados_sim_solver_sfun.in.c` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/matlab_templates/acados_solver_sfun.in.c` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/matlab_templates/main_mex.in.c` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/matlab_templates/make_main_mex.in.m` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/matlab_templates/make_mex.in.m` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/matlab_templates/make_sfun.in.m` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/matlab_templates/make_sfun_sim.in.m` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/matlab_templates/mex_solver.in.m` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/c_templates_tera/model.in.h` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/casadi_function_generation.py` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/custom_update_templates/custom_update_function_zoro_template.in.c` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/custom_update_templates/custom_update_function_zoro_template.in.h` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/gnsf/__init__.py` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/gnsf/check_reformulation.py` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/gnsf/detect_affine_terms_reduce_nonlinearity.py` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/gnsf/detect_gnsf_structure.py` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/gnsf/determine_input_nonlinearity_function.py` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/gnsf/determine_trivial_gnsf_transcription.py` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/gnsf/matlab to python.md` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/gnsf/reformulate_with_LOS.py` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/gnsf/reformulate_with_invertible_E_mat.py` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/gnsf/structure_detection_print_summary.py` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/simulink_default_opts.json` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/utils.py` | third-party dependency | VERIFIED |
| `third_party/acados/acados_template/zoro_description.py` | third-party dependency | VERIFIED |
| `third_party/acados/build.sh` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/dense_qp/dense_qp_common.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/dense_qp/dense_qp_daqp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/dense_qp/dense_qp_hpipm.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/dense_qp/dense_qp_ooqp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/dense_qp/dense_qp_qore.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/dense_qp/dense_qp_qpoases.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_common.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_constraints_bgh.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_constraints_bgp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_constraints_common.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_cost_common.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_cost_conl.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_cost_external.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_cost_ls.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_cost_nls.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_dynamics_common.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_dynamics_cont.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_dynamics_disc.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_reg_common.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_reg_convexify.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_reg_mirror.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_reg_noreg.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_reg_project.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_reg_project_reduc_hess.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_sqp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_nlp/ocp_nlp_sqp_rti.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_qp/ocp_qp_common.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_qp/ocp_qp_common_frontend.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_qp/ocp_qp_full_condensing.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_qp/ocp_qp_hpipm.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_qp/ocp_qp_hpmpc.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_qp/ocp_qp_ooqp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_qp/ocp_qp_osqp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_qp/ocp_qp_partial_condensing.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_qp/ocp_qp_qpdunes.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/ocp_qp/ocp_qp_xcond_solver.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/sim/sim_collocation_utils.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/sim/sim_common.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/sim/sim_erk_integrator.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/sim/sim_gnsf.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/sim/sim_irk_integrator.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/sim/sim_lifted_irk_integrator.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/utils/external_function_generic.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/utils/math.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/utils/mem.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/utils/print.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/utils/strsep.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/utils/timing.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados/utils/types.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados_c/condensing_interface.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados_c/dense_qp_interface.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados_c/external_function_interface.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados_c/ocp_nlp_interface.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados_c/ocp_qp_interface.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/acados_c/sim_interface.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_block_size.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_common.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_d_aux.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_d_aux_ext_dep.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_d_aux_ext_dep_ref.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_d_aux_old.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_d_aux_ref.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_d_aux_test.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_d_blas.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_d_blas_api.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_d_blasfeo_api.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_d_blasfeo_api_ref.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_d_blasfeo_hp_api.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_d_blasfeo_ref_api.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_d_kernel.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_i_aux_ext_dep.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_m_aux.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_memory.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_naming.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_processor_features.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_s_aux.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_s_aux_ext_dep.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_s_aux_ext_dep_ref.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_s_aux_old.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_s_aux_ref.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_s_aux_test.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_s_blas.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_s_blas_api.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_s_blasfeo_api.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_s_blasfeo_api_ref.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_s_blasfeo_ref_api.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_s_kernel.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_stdlib.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_target.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_timing.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/blasfeo_v_aux_ext_dep.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/d_blas.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/d_blas_64.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/s_blas.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/blasfeo/include/s_blas_64.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_aux_mem.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_aux_string.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_common.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_cast_qcqp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_cond.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_cond_aux.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_cond_qcqp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_core_qp_ipm.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_core_qp_ipm_aux.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_dense_qcqp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_dense_qcqp_dim.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_dense_qcqp_ipm.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_dense_qcqp_res.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_dense_qcqp_sol.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_dense_qcqp_utils.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_dense_qp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_dense_qp_dim.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_dense_qp_ipm.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_dense_qp_kkt.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_dense_qp_res.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_dense_qp_sol.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_dense_qp_utils.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_ocp_qcqp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_ocp_qcqp_dim.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_ocp_qcqp_ipm.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_ocp_qcqp_res.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_ocp_qcqp_sol.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_ocp_qcqp_utils.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_ocp_qp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_ocp_qp_dim.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_ocp_qp_ipm.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_ocp_qp_kkt.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_ocp_qp_red.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_ocp_qp_res.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_ocp_qp_sol.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_ocp_qp_utils.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_part_cond.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_part_cond_qcqp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_sim_erk.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_sim_rk.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_tree_ocp_qcqp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_tree_ocp_qcqp_dim.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_tree_ocp_qcqp_ipm.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_tree_ocp_qcqp_res.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_tree_ocp_qcqp_sol.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_tree_ocp_qcqp_utils.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_tree_ocp_qp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_tree_ocp_qp_dim.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_tree_ocp_qp_ipm.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_tree_ocp_qp_kkt.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_tree_ocp_qp_res.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_tree_ocp_qp_sol.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_d_tree_ocp_qp_utils.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_m_dense_qp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_m_dense_qp_dim.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_m_ocp_qp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_m_ocp_qp_ipm_hard.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_m_ocp_qp_kkt.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_cast_qcqp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_cond.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_cond_aux.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_cond_qcqp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_core_qp_ipm.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_core_qp_ipm_aux.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_dense_qcqp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_dense_qcqp_dim.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_dense_qcqp_ipm.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_dense_qcqp_res.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_dense_qcqp_sol.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_dense_qcqp_utils.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_dense_qp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_dense_qp_dim.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_dense_qp_ipm.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_dense_qp_kkt.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_dense_qp_res.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_dense_qp_sol.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_dense_qp_utils.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_ocp_qcqp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_ocp_qcqp_dim.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_ocp_qcqp_ipm.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_ocp_qcqp_res.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_ocp_qcqp_sol.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_ocp_qcqp_utils.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_ocp_qp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_ocp_qp_dim.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_ocp_qp_ipm.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_ocp_qp_kkt.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_ocp_qp_red.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_ocp_qp_res.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_ocp_qp_sol.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_ocp_qp_utils.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_part_cond.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_part_cond_qcqp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_sim_erk.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_sim_rk.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_tree_ocp_qcqp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_tree_ocp_qcqp_dim.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_tree_ocp_qcqp_ipm.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_tree_ocp_qcqp_res.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_tree_ocp_qcqp_sol.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_tree_ocp_qcqp_utils.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_tree_ocp_qp.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_tree_ocp_qp_dim.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_tree_ocp_qp_ipm.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_tree_ocp_qp_kkt.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_tree_ocp_qp_res.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_tree_ocp_qp_sol.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_s_tree_ocp_qp_utils.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_scenario_tree.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_timing.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/hpipm/include/hpipm_tree.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/qpOASES_e/Bounds.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/qpOASES_e/Constants.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/qpOASES_e/ConstraintProduct.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/qpOASES_e/Constraints.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/qpOASES_e/Flipper.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/qpOASES_e/Indexlist.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/qpOASES_e/Matrices.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/qpOASES_e/MessageHandling.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/qpOASES_e/Options.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/qpOASES_e/QProblem.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/qpOASES_e/QProblemB.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/qpOASES_e/Types.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/qpOASES_e/UnitTesting.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/qpOASES_e/Utils.h` | third-party dependency | VERIFIED |
| `third_party/acados/include/qpOASES_e/extras/OQPinterface.h` | third-party dependency | VERIFIED |
| `third_party/acados/larch64/lib/libacados.so` | third-party dependency | VERIFIED |
| `third_party/acados/larch64/lib/libblasfeo.so` | third-party dependency | VERIFIED |
| `third_party/acados/larch64/lib/libhpipm.so` | third-party dependency | VERIFIED |
| `third_party/acados/larch64/lib/libqpOASES_e.so` | third-party dependency | VERIFIED |
| `third_party/acados/larch64/lib/libqpOASES_e.so.3.1` | third-party dependency | VERIFIED |
| `third_party/acados/larch64/t_renderer` | third-party dependency | VERIFIED |
| `third_party/acados/x86_64/lib/libacados.so` | third-party dependency | VERIFIED |
| `third_party/acados/x86_64/lib/libblasfeo.so` | third-party dependency | VERIFIED |
| `third_party/acados/x86_64/lib/libhpipm.so` | third-party dependency | VERIFIED |
| `third_party/acados/x86_64/lib/libqpOASES_e.so` | third-party dependency | VERIFIED |
| `third_party/acados/x86_64/lib/libqpOASES_e.so.3.1` | third-party dependency | VERIFIED |
| `third_party/acados/x86_64/t_renderer` | third-party dependency | VERIFIED |
| `third_party/bootstrap/.gitignore` | third-party dependency | VERIFIED |
| `third_party/bootstrap/bootstrap-icons.svg` | third-party dependency | VERIFIED |
| `third_party/bootstrap/pull.sh` | third-party dependency | VERIFIED |
| `third_party/catch2/include/catch2/catch.hpp` | third-party dependency | VERIFIED |
| `third_party/catch2/include/catch2/catch_reporter_automake.hpp` | third-party dependency | VERIFIED |
| `third_party/catch2/include/catch2/catch_reporter_sonarqube.hpp` | third-party dependency | VERIFIED |
| `third_party/catch2/include/catch2/catch_reporter_tap.hpp` | third-party dependency | VERIFIED |
| `third_party/catch2/include/catch2/catch_reporter_teamcity.hpp` | third-party dependency | VERIFIED |
| `third_party/json11/json11.cpp` | third-party dependency | VERIFIED |
| `third_party/json11/json11.hpp` | third-party dependency | VERIFIED |
| `third_party/kaitai/custom_decoder.h` | third-party dependency | VERIFIED |
| `third_party/kaitai/exceptions.h` | third-party dependency | VERIFIED |
| `third_party/kaitai/kaitaistream.cpp` | third-party dependency | VERIFIED |
| `third_party/kaitai/kaitaistream.h` | third-party dependency | VERIFIED |
| `third_party/kaitai/kaitaistruct.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/.gitignore` | third-party dependency | VERIFIED |
| `third_party/libyuv/Darwin/lib/libyuv.a` | third-party dependency | VERIFIED |
| `third_party/libyuv/LICENSE` | third-party dependency | VERIFIED |
| `third_party/libyuv/aarch64` | third-party dependency | VERIFIED |
| `third_party/libyuv/build.sh` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/basic_types.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/compare.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/compare_row.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/convert.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/convert_argb.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/convert_from.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/convert_from_argb.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/cpu_id.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/macros_msa.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/mjpeg_decoder.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/planar_functions.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/rotate.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/rotate_argb.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/rotate_row.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/row.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/scale.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/scale_argb.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/scale_row.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/version.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/include/libyuv/video_common.h` | third-party dependency | VERIFIED |
| `third_party/libyuv/larch64/lib/libyuv.a` | third-party dependency | VERIFIED |
| `third_party/libyuv/x86_64/include` | third-party dependency | VERIFIED |
| `third_party/libyuv/x86_64/lib/libyuv.a` | third-party dependency | VERIFIED |
| `third_party/linux/include/linux/ion.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/media/cam_cpas.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/media/cam_defs.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/media/cam_fd.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/media/cam_icp.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/media/cam_isp.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/media/cam_isp_ife.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/media/cam_isp_vfe.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/media/cam_jpeg.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/media/cam_lrme.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/media/cam_req_mgr.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/media/cam_sensor.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/media/cam_sensor_cmn_header.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/media/cam_sync.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/msm_cam_sensor.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/msm_camsensor_sdk.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/msm_ion.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/msm_kgsl.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/msm_media_info.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/msmb_camera.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/msmb_isp.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/msmb_ispif.h` | third-party dependency | VERIFIED |
| `third_party/linux/include/v4l2-controls.h` | third-party dependency | VERIFIED |
| `third_party/opencl/include/CL/cl.h` | third-party dependency | VERIFIED |
| `third_party/opencl/include/CL/cl_d3d10.h` | third-party dependency | VERIFIED |
| `third_party/opencl/include/CL/cl_d3d11.h` | third-party dependency | VERIFIED |
| `third_party/opencl/include/CL/cl_dx9_media_sharing.h` | third-party dependency | VERIFIED |
| `third_party/opencl/include/CL/cl_egl.h` | third-party dependency | VERIFIED |
| `third_party/opencl/include/CL/cl_ext.h` | third-party dependency | VERIFIED |
| `third_party/opencl/include/CL/cl_ext_qcom.h` | third-party dependency | VERIFIED |
| `third_party/opencl/include/CL/cl_gl.h` | third-party dependency | VERIFIED |
| `third_party/opencl/include/CL/cl_gl_ext.h` | third-party dependency | VERIFIED |
| `third_party/opencl/include/CL/cl_platform.h` | third-party dependency | VERIFIED |
| `third_party/opencl/include/CL/opencl.h` | third-party dependency | VERIFIED |
| `third_party/qrcode/QrCode.cc` | third-party dependency | VERIFIED |
| `third_party/qrcode/QrCode.hpp` | third-party dependency | VERIFIED |
| `third_party/qt5/larch64/bin/lrelease` | third-party dependency | VERIFIED |
| `third_party/qt5/larch64/bin/lupdate` | third-party dependency | VERIFIED |
| `third_party/raylib/.gitignore` | third-party dependency | VERIFIED |
| `third_party/raylib/Darwin/libraylib.a` | third-party dependency | VERIFIED |
| `third_party/raylib/build.sh` | third-party dependency | VERIFIED |
| `third_party/raylib/include/raygui.h` | third-party dependency | VERIFIED |
| `third_party/raylib/include/raylib.h` | third-party dependency | VERIFIED |
| `third_party/raylib/include/raymath.h` | third-party dependency | VERIFIED |
| `third_party/raylib/include/rlgl.h` | third-party dependency | VERIFIED |
| `third_party/raylib/larch64/libraylib.a` | third-party dependency | VERIFIED |
| `third_party/raylib/x86_64/libraylib.a` | third-party dependency | VERIFIED |
| `third_party/snpe/aarch64-ubuntu-gcc7.5/libPlatformValidatorShared.so` | third-party dependency | VERIFIED |
| `third_party/snpe/aarch64-ubuntu-gcc7.5/libSNPE.so` | third-party dependency | VERIFIED |
| `third_party/snpe/aarch64-ubuntu-gcc7.5/libcalculator.so` | third-party dependency | VERIFIED |
| `third_party/snpe/aarch64-ubuntu-gcc7.5/libhta.so` | third-party dependency | VERIFIED |
| `third_party/snpe/aarch64-ubuntu-gcc7.5/libsnpe_dsp_domains_v2.so` | third-party dependency | VERIFIED |
| `third_party/snpe/dsp/libcalculator_skel.so` | third-party dependency | VERIFIED |
| `third_party/snpe/dsp/libsnpe_dsp_v65_domains_v2_skel.so` | third-party dependency | VERIFIED |
| `third_party/snpe/dsp/libsnpe_dsp_v66_domains_v2_skel.so` | third-party dependency | VERIFIED |
| `third_party/snpe/dsp/libsnpe_dsp_v68_domains_v3_skel.so` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DiagLog/IDiagLog.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DiagLog/Options.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlContainer/IDlContainer.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/DlEnums.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/DlError.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/DlOptional.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/DlVersion.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/IBufferAttributes.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/IOBufferDataTypeMap.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/ITensor.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/ITensorFactory.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/ITensorItr.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/ITensorItrImpl.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/IUDL.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/IUserBuffer.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/IUserBufferFactory.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/PlatformConfig.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/RuntimeList.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/String.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/StringList.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/TensorMap.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/TensorShape.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/TensorShapeMap.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/UDLContext.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/UDLFunc.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/UserBufferMap.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/UserMemoryMap.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/DlSystem/ZdlExportDefine.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/PlatformValidator/PlatformValidator.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/SNPE/ApplicationBufferMap.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/SNPE/PSNPE.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/SNPE/RuntimeConfigList.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/SNPE/SNPE.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/SNPE/SNPEBuilder.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/SNPE/SNPEFactory.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/SNPE/UserBufferList.hpp` | third-party dependency | VERIFIED |
| `third_party/snpe/include/SnpeUdo/UdoBase.h` | third-party dependency | VERIFIED |
| `third_party/snpe/include/SnpeUdo/UdoImpl.h` | third-party dependency | VERIFIED |
| `third_party/snpe/include/SnpeUdo/UdoImplCpu.h` | third-party dependency | VERIFIED |
| `third_party/snpe/include/SnpeUdo/UdoImplDsp.h` | third-party dependency | VERIFIED |
| `third_party/snpe/include/SnpeUdo/UdoImplGpu.h` | third-party dependency | VERIFIED |
| `third_party/snpe/include/SnpeUdo/UdoReg.h` | third-party dependency | VERIFIED |
| `third_party/snpe/include/SnpeUdo/UdoShared.h` | third-party dependency | VERIFIED |
| `third_party/snpe/larch64` | third-party dependency | VERIFIED |
| `third_party/snpe/x86_64` | third-party dependency | VERIFIED |
| `third_party/snpe/x86_64-linux-clang/libHtpPrepare.so` | third-party dependency | VERIFIED |
| `third_party/snpe/x86_64-linux-clang/libSNPE.so` | third-party dependency | VERIFIED |
| `third_party/snpe/x86_64-linux-clang/libomp.so` | third-party dependency | VERIFIED |
| `tinygrad_repo` | source | VERIFIED |

## Unknowns

- UNKNOWN: Runtime execution, platform availability, and hardware-specific behavior are not proven by this file documentation phase.

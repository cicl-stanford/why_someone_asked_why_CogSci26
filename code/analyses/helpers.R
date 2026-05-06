# helpers.R --------------------------------------------------------------
# Shared helpers for `data_analyses_experiments.Rmd` (Experiment 1).
#
# Assumes these packages are already attached by the calling script:
#   tidyverse, jsonlite, brms, psych, patchwork, ggh4x.
#
# Sections:
#   1. Constants
#   2. Mappings (conditions, models, display names)
#   3. Canonical choice texts
#   4. String / id utilities
#   5. Data IO + reshaping
#   6. Statistical helpers (correlations, ELPD, distributions, CE)
#   7. Bootstrap helpers
#   8. Plot configuration (palettes, themes, labels)
#   9. Plot helpers
#  10. Model-summary printing helpers
# ------------------------------------------------------------------------


# 1. CONSTANTS -----------------------------------------------------------

ANALYSIS_SEED  <- 12345L
BOOT_N_DEFAULT <- 2000L
CHOICE_LEVELS  <- c("A", "B", "C")
CONDITIONS_ALL <- c("foil", "prior", "close", "hindsight")
LLM_MODELS     <- c("llama", "mistral", "qwen", "gpt5_2")


# 2. MAPPINGS ------------------------------------------------------------

# Single source of truth for condition-name normalization.
# Accepts both human CSV labels (e.g. "foil_selection") and LLM directory
# names (e.g. "foil"). Maps every input to the canonical internal value
# used throughout the pipeline.
condition_map <- c(
  # foil-selection condition: human CSVs say "foil_selection",
  # LLM result directories use "foil".
  foil                  = "foil",
  foil_selection        = "foil",
  # other conditions: same key in both sources.
  prior_expectation     = "prior",
  closeness             = "close",
  hindsight_expectation = "hindsight"
)

# Directory names used by the LLM sampling pipeline.
llm_condition_dirs <- c("foil", "prior_expectation", "closeness", "hindsight_expectation")

model_map_llm_dir <- c(
  "together_meta_llama_Meta_Llama_3.1_70B_Instruct_Turbo" = "llama",
  "ollama_mistral:7b"                                     = "mistral",
  "ollama_qwen2.5:7b"                                     = "qwen",
  "openai_gpt_5.2"                                        = "gpt5_2"
)

# Single source of truth for nice model names in plots.
llm_display_names <- c(
  llama   = "Llama-3.1-70B\nInstruct-Turbo",
  mistral = "Mistral-7B",
  qwen    = "Qwen2.5-7B",
  gpt5_2  = "GPT-5.2"
)

# 3. CANONICAL CHOICE TEXTS ----------------------------------------------

foil_selection_choices <- c(
  "Why did Sally instead of Frank open the window?",
  "Why did Justin put on his rain jacket instead of offering rain protection to Frank?",
  "Why did Percy screw the screw into the tabletop instead of into the table leg?",
  "Why did Robert go surfing on Saturday instead of Sunday?",
  "Why did Tina instead of Tom walk their dog at night?",

  "Why did Sally open the window instead of not opening it?",
  "Why did Justin put on his rain jacket instead of not using it?",
  "Why did Percy screw the screw instead of hammering a nail into the tabletop?",
  "Why did Robert go surfing instead of going on a hike on Saturday?",
  "Why did Tina walk their dog at night instead of not walking it in general?",

  "Why did Sally open the window instead of turning on the air conditioning?",
  "Why did Justin put on his rain jacket instead of his rain poncho?",
  "Why did Percy instead of Mohammed screw the screw into the tabletop?",
  "Why did Robert go surfing instead of not go surfing on Saturday?",
  "Why did Tina walk their dog at night instead of walking it during the day?"
)

exp_choices <- c(
  "Frank opens the window.",
  "Justin offers rain protection to Frank.",
  "Percy screws the screw into the table leg.",
  "Robert went surfing on Sunday.",
  "Tom walks their dog at night.",

  "Sally does not open the window.",
  "Justin does not put on his rain jacket.",
  "Percy hammers a nail into the tabletop.",
  "Robert went on a hike on Saturday.",
  "Tina does not walk their dog.",

  "Sally turns on the air conditioning.",
  "Justin puts on his rain poncho.",
  "Mohammed screws the screw into the tabletop.",
  "Robert did not go surfing on Saturday.",
  "Tina walks their dog during the day."
)

positions <- c(rep(1, 5), rep(2, 5), rep(3, 5))

# scenario × factor_level (1..3) -> foil question text; same order as
# `foil_selection_choices`: index = scenario_num + (factor_level - 1) * 5.
choice_lookup_foil <- tibble::tibble(
  scenario = rep(paste0("s", 1:5), each = 3L),
  factor_level = as.character(rep(1:3, times = 5L))
) %>%
  dplyr::mutate(
    idx = as.integer(sub("^s", "", scenario)) +
      (as.integer(factor_level) - 1L) * 5L,
    choice = foil_selection_choices[idx]
  ) %>%
  dplyr::select(scenario, factor_level, choice)


# 4. STRING / ID UTILITIES -----------------------------------------------

recode_condition_safe <- function(x, map_vec) {
  x <- tolower(trimws(as.character(x)))
  out <- unname(map_vec[x])
  out[is.na(out)] <- NA_character_
  out
}

derive_scenario_context <- function(vignette_id) {
  vignette_id_chr <- as.character(vignette_id)
  tibble::tibble(
    vignette_id = vignette_id_chr,
    scenario    = stringr::str_extract(vignette_id_chr, "s[1-5]"),
    context     = stringr::str_extract(vignette_id_chr, "c[1-3]")
  )
}

canonicalize_choice <- function(x) {
  x <- tolower(trimws(as.character(x)))
  x <- gsub("\\s+", " ", x)
  x <- gsub("\\.$", "", x)        # drop trailing period
  x <- gsub("\\?$", "", x)        # drop trailing question mark
  x <- gsub("in general", "", x)
  x <- gsub("\\s+", " ", x)
  trimws(x)
}

choice_letter_from_text <- function(choice_text, experiment_type) {
  lookup <- if (experiment_type == "foil") foil_selection_choices else exp_choices
  pos_vec <- positions
  names(pos_vec) <- canonicalize_choice(lookup)
  pos <- unname(pos_vec[canonicalize_choice(choice_text)])
  if (is.na(pos)) return(NA_character_)
  CHOICE_LEVELS[pos]
}

factor_level_to_option <- function(x) {
  dplyr::case_when(
    as.character(x) == "1" ~ "A",
    as.character(x) == "2" ~ "B",
    as.character(x) == "3" ~ "C",
    TRUE ~ NA_character_
  )
}


# 5. DATA IO + RESHAPING -------------------------------------------------

matrix_to_long_df <- function(M, value_name = "value") {
  M <- as.matrix(M)
  as.data.frame(M) %>%
    tibble::rownames_to_column("outcome") %>%
    tidyr::pivot_longer(
      cols = -outcome,
      names_to = "term",
      values_to = value_name
    )
}

read_human_responses <- function(directory) {
  files <- list.files(directory, pattern = "\\.csv$", full.names = TRUE)
  if (length(files) == 0) stop("No CSV files found in '", directory, "'.")

  raw_list <- lapply(files, function(file) {
    df <- utils::read.csv(file, stringsAsFactors = FALSE)
    df[["participant_id"]] <- gsub("\\.csv$", "", basename(file))
    df
  })
  raw <- dplyr::bind_rows(raw_list)

  raw %>%
    dplyr::filter(trial_type == "survey-multi-choice") %>%
    dplyr::mutate(
      response_data = purrr::map(response, ~jsonlite::fromJSON(.)),
      choice_text   = purrr::map_chr(response_data, ~.$Q0),
      vignette_id   = paste0(
        stringr::str_extract(trial, "s[1-5]"), "_",
        stringr::str_extract(trial, "c[1-3]")
      ),
      condition  = recode_condition_safe(condition, condition_map),
      choice     = purrr::map2_chr(choice_text, condition,
                                   ~choice_letter_from_text(.x, .y)),
      agent_type = "human",
      model      = "human"
    ) %>%
    dplyr::select(agent_type, model, condition, vignette_id, participant_id, choice) %>%
    dplyr::filter(!is.na(condition), !is.na(choice))
}

read_human_demographics <- function(directory) {
  files <- list.files(directory, pattern = "\\.csv$", full.names = TRUE)
  if (length(files) == 0) stop("No CSV files found in '", directory, "'.")

  raw_list <- lapply(files, function(file) {
    df <- utils::read.csv(file, stringsAsFactors = FALSE)
    df[["participant_id"]] <- gsub("\\.csv$", "", basename(file))
    df
  })
  raw <- dplyr::bind_rows(raw_list)

  pick_or_na <- function(x, key) {
    out <- x[[key]]
    if (is.null(out)) NA_character_ else as.character(out)
  }

  demo_raw <- raw %>%
    dplyr::filter(trial_type == "survey-html-form") %>%
    dplyr::transmute(
      participant_id,
      condition = recode_condition_safe(condition, condition_map),
      response_data = purrr::map(response, ~jsonlite::fromJSON(.))
    ) %>%
    dplyr::mutate(
      age = purrr::map_dbl(response_data, ~ suppressWarnings(as.numeric(.x$age))),
      gender = purrr::map_chr(response_data, ~ pick_or_na(.x, "gender")),
      race = purrr::map_chr(response_data, ~ pick_or_na(.x, "race")),
      ethnicity = purrr::map_chr(response_data, ~ pick_or_na(.x, "ethnicity"))
    ) %>%
    dplyr::select(participant_id, condition, age, gender, race, ethnicity)

  demo_raw %>%
    dplyr::filter(!is.na(condition)) %>%
    dplyr::mutate(
      gender = dplyr::na_if(trimws(gender), ""),
      race = dplyr::na_if(trimws(race), ""),
      ethnicity = dplyr::na_if(trimws(ethnicity), "")
    )
}

summarize_demographics <- function(demo_df) {
  age_summary <- demo_df %>%
    dplyr::summarise(
      n = dplyr::n(),
      age_median = stats::median(age, na.rm = TRUE),
      age_min = min(age, na.rm = TRUE),
      age_max = max(age, na.rm = TRUE)
    )

  by_condition_n <- demo_df %>%
    dplyr::count(condition, name = "n") %>%
    dplyr::arrange(condition)

  gender_counts <- demo_df %>%
    dplyr::count(gender, sort = TRUE, name = "n") %>%
    dplyr::mutate(percent = 100 * n / sum(n, na.rm = TRUE))

  race_counts <- demo_df %>%
    dplyr::count(race, sort = TRUE, name = "n") %>%
    dplyr::mutate(percent = 100 * n / sum(n, na.rm = TRUE))

  ethnicity_counts <- demo_df %>%
    dplyr::count(ethnicity, sort = TRUE, name = "n") %>%
    dplyr::mutate(percent = 100 * n / sum(n, na.rm = TRUE))

  list(
    age_summary = age_summary,
    by_condition_n = by_condition_n,
    gender_counts = gender_counts,
    race_counts = race_counts,
    ethnicity_counts = ethnicity_counts
  )
}

read_llm_condition_model <- function(condition_dirname, model_dirname, llm_results_dir) {
  files <- list.files(
    file.path(llm_results_dir, condition_dirname, model_dirname),
    pattern = "\\.json$",
    full.names = TRUE
  )
  if (length(files) == 0) return(tibble::tibble())

  model     <- unname(model_map_llm_dir[model_dirname])
  condition <- unname(condition_map[condition_dirname])
  if (is.na(model) || is.na(condition)) return(tibble::tibble())

  purrr::map(files, function(file) {
    trial   <- jsonlite::fromJSON(file)
    samples <- tibble::as_tibble(trial$samples)
    if (nrow(samples) == 0) return(tibble::tibble())

    vignette_id <- paste0(
      stringr::str_extract(trial$trial_id, "s[1-5]"), "_",
      stringr::str_extract(trial$trial_id, "c[1-3]")
    )

    tibble::tibble(
      agent_type     = "llm",
      model          = model,
      condition      = condition,
      vignette_id    = vignette_id,
      participant_id = NA_character_,
      choice         = toupper(trimws(samples$choice_letter))
    )
  }) %>%
    dplyr::bind_rows() %>%
    dplyr::filter(choice %in% CHOICE_LEVELS)
}

read_all_llm_responses <- function(llm_results_dir,
                                   condition_dirs = llm_condition_dirs,
                                   model_dirs     = names(model_map_llm_dir)) {
  purrr::map(condition_dirs, function(cdir) {
    purrr::map(model_dirs, function(mdir) {
      read_llm_condition_model(cdir, mdir, llm_results_dir = llm_results_dir)
    }) %>% dplyr::bind_rows()
  }) %>% dplyr::bind_rows()
}

# Filter `dat` to one (model, condition) pair and return the standard
# multinomial-model subset.
make_choice_subset <- function(dat, model_name, cond) {
  dat %>%
    dplyr::filter(model == model_name, condition == cond) %>%
    dplyr::transmute(
      vignette_id    = as.character(vignette_id),
      participant_id = participant_id,
      choice         = factor(choice, levels = CHOICE_LEVELS)
    )
}


# 6. STATISTICAL HELPERS -------------------------------------------------

get_corr_summary <- function(df) {
  mat <- df %>%
    dplyr::select(foil_selection, closeness, prior_expectation, hindsight_expectation) %>%
    as.data.frame()

  ct      <- psych::corr.test(mat, use = "pairwise", method = "pearson")
  cor_mat <- ct$r

  list(
    n             = nrow(mat),
    cor_H1_foil_exp        = cor_mat["foil_selection",    "prior_expectation"],
    cor_H2_foil_clos        = cor_mat["foil_selection",    "closeness"],
    cor_H3_foil_hind        = cor_mat["foil_selection",    "hindsight_expectation"],
    cor_exp_hind  = cor_mat["prior_expectation", "hindsight_expectation"],
    cor_clos_hind = cor_mat["closeness",         "hindsight_expectation"],
    cor_clos_exp  = cor_mat["closeness",         "prior_expectation"],
    corr_test     = ct
  )
}

# Numerically stable log(mean(exp(x)))
log_mean_exp <- function(x) {
  m <- max(x)
  m + log(mean(exp(x - m)))
}

# Test-set ELPD and SE for a brmsfit on `newdata`.
elpd_test <- function(fit, newdata) {
  ll <- brms::log_lik(fit, newdata = newdata, allow_new_levels = TRUE)
  lpd_pointwise <- apply(ll, 2, log_mean_exp)
  list(
    elpd_total    = sum(lpd_pointwise),
    se_total      = sqrt(length(lpd_pointwise) * stats::var(lpd_pointwise)),
    lpd_pointwise = lpd_pointwise
  )
}

# Pairwise ELPD difference (A - B) with SE.
compare_elpd <- function(A, B) {
  d <- A$lpd_pointwise - B$lpd_pointwise
  c(
    diff = sum(d),
    se   = sqrt(length(d) * stats::var(d))
  )
}

# Build vignette-level distribution. alpha = NULL -> empirical;
# else Dirichlet smoothing with concentration alpha.
make_dist <- function(raw_df, alpha = NULL) {
  raw_df %>%
    dplyr::mutate(
      vignette_id = as.character(vignette_id),
      choice      = factor(choice, levels = CHOICE_LEVELS)
    ) %>%
    dplyr::count(vignette_id, choice, name = "n") %>%
    tidyr::complete(vignette_id, choice = CHOICE_LEVELS, fill = list(n = 0)) %>%
    dplyr::group_by(vignette_id) %>%
    dplyr::mutate(
      p = if (is.null(alpha)) {
        n / sum(n)
      } else {
        (n + alpha) / (sum(n) + length(CHOICE_LEVELS) * alpha)
      }
    ) %>%
    dplyr::ungroup() %>%
    dplyr::select(vignette_id, choice, p)
}

# Cross-entropy H(human, llm) per vignette + bootstrap summary
cross_entropy_human_to_llm <- function(llm_raw_one_model, human_dist,
                                       alpha_llm = 0.5, n_boot = 5000) {
  llm_dist <- make_dist(llm_raw_one_model, alpha = alpha_llm) %>%
    dplyr::rename(p_llm = p)

  ce_v <- human_dist %>%
    dplyr::left_join(llm_dist, by = c("vignette_id", "choice")) %>%
    dplyr::mutate(term = p_human * log(p_llm)) %>%
    dplyr::group_by(vignette_id) %>%
    dplyr::summarize(cross_entropy = -sum(term), .groups = "drop")

  mean_ce          <- mean(ce_v$cross_entropy)
  ce_uniform       <- -log(1 / length(CHOICE_LEVELS))
  delta_vs_uniform <- ce_uniform - mean_ce

  boot_means <- replicate(n_boot, mean(sample(ce_v$cross_entropy, replace = TRUE)))
  ci_ce      <- stats::quantile(boot_means, c(0.025, 0.5, 0.975), names = FALSE)
  boot_delta <- ce_uniform - boot_means
  ci_delta   <- stats::quantile(boot_delta, c(0.025, 0.5, 0.975), names = FALSE)

  list(
    per_vignette = ce_v,
    summary = tibble::tibble(
      mean_ce_nats     = mean_ce,
      ce_uniform_nats  = ce_uniform,
      delta_vs_uniform = delta_vs_uniform,
      ce_ci_low  = ci_ce[1],    ce_ci_med  = ci_ce[2],    ce_ci_high  = ci_ce[3],
      delta_ci_low = ci_delta[1], delta_ci_med = ci_delta[2], delta_ci_high = ci_delta[3],
      alpha_llm  = alpha_llm,   n_boot       = n_boot
    )
  )
}

# Single split-half human cross-entropy realization.
split_half_ce_one <- function(human_cond_df, alpha_smooth = 0.5) {
  all_pids  <- unique(human_cond_df$participant_id)
  n_pids    <- length(all_pids)
  half1_ids <- sample(all_pids, floor(n_pids / 2), replace = FALSE)
  half2_ids <- setdiff(all_pids, half1_ids)

  h1 <- human_cond_df %>% dplyr::filter(participant_id %in% half1_ids) %>%
    dplyr::select(vignette_id, choice)
  h2 <- human_cond_df %>% dplyr::filter(participant_id %in% half2_ids) %>%
    dplyr::select(vignette_id, choice)

  d1 <- make_dist(h1, alpha = NULL)         %>% dplyr::rename(p_target = p)
  d2 <- make_dist(h2, alpha = alpha_smooth) %>% dplyr::rename(p_pred   = p)

  d1 %>%
    dplyr::left_join(d2, by = c("vignette_id", "choice")) %>%
    dplyr::mutate(term = p_target * log(p_pred)) %>%
    dplyr::group_by(vignette_id) %>%
    dplyr::summarize(ce = -sum(term), .groups = "drop") %>%
    dplyr::pull(ce) %>%
    mean()
}


# 7. BOOTSTRAP HELPERS ---------------------------------------------------

# Generic bootstrap CI of option percentages within (group_cols).
# Returns a long table with one row per (group_cols, option) and
# columns named via `lo_name` / `hi_name`.
bootstrap_percent_ci <- function(dat,
                                 group_cols,
                                 option_col    = "choice",
                                 option_levels = CHOICE_LEVELS,
                                 n_boot        = BOOT_N_DEFAULT,
                                 lo_name       = "lo",
                                 hi_name       = "hi") {
  dat <- dat %>%
    dplyr::mutate(option = factor(.data[[option_col]], levels = option_levels))

  grps <- dat %>%
    dplyr::group_by(dplyr::across(dplyr::all_of(group_cols))) %>%
    dplyr::group_split()

  boot_list <- vector("list", n_boot)

  for (b in seq_len(n_boot)) {
    out <- purrr::map(grps, function(g) {
      if (nrow(g) == 0) {
        key_vals <- g[0, group_cols, drop = FALSE]
        if (nrow(key_vals) == 0) return(tibble::tibble())
        tab0 <- tibble::tibble(
          option  = factor(option_levels, levels = option_levels),
          percent = 0
        )
        return(dplyr::bind_cols(
          key_vals[rep(1L, nrow(tab0)), , drop = FALSE],
          tab0
        ))
      }

      key_vals <- g[1, group_cols, drop = FALSE]
      s <- dplyr::slice_sample(g, n = nrow(g), replace = TRUE)

      tab <- s %>%
        dplyr::count(option, name = "n") %>%
        tidyr::complete(
          option = factor(option_levels, levels = option_levels),
          fill = list(n = 0)
        ) %>%
        dplyr::mutate(percent = 100 * n / sum(n))

      dplyr::bind_cols(
        key_vals[rep(1L, nrow(tab)), , drop = FALSE],
        tab
      )
    }) %>% dplyr::bind_rows()

    out$..b <- b
    boot_list[[b]] <- out
  }

  boot_df <- dplyr::bind_rows(boot_list)

  ci <- boot_df %>%
    dplyr::group_by(dplyr::across(dplyr::all_of(c(group_cols, "option")))) %>%
    dplyr::summarise(
      !!lo_name := stats::quantile(percent, 0.025, na.rm = TRUE),
      !!hi_name := stats::quantile(percent, 0.975, na.rm = TRUE),
      .groups   = "drop"
    )

  ci %>% dplyr::mutate(option = as.character(option))
}

# Bootstrap 2.5/50/97.5 quantiles for a 0/1 indicator vector.
boot_ci01 <- function(x01, B = BOOT_N_DEFAULT) {
  n <- length(x01)
  boots <- replicate(B, mean(sample(x01, size = n, replace = TRUE)))
  stats::quantile(boots, probs = c(0.025, 0.5, 0.975), names = TRUE)
}


# 8. PLOT CONFIGURATION --------------------------------------------------

# Single bar color per condition. 
cond_bar_color <- c(
  foil      = "#83cbea",
  prior     = "#ffc000",
  close     = "#91d04f",
  hindsight = "#c074bb"
)

# Scatterplot ribbons / lines (credible interval and model prediction).
scatter_interval_fill <- c("95% Credible Interval" = "grey70")
scatter_pred_color    <- c("Model Prediction"      = "black")

# Prediction-plot colors (same for human and LLM).
# Order matches H1 → H2 → H3 → H4 (prior-only, +closeness, +hindsight, full model), same as scatter panels.
prediction_type_levels <- c(
  "pred_model_foil_prior_exp",
  "pred_model_foil_closeness",
  "pred_model_foil_hindsight_exp",
  "pred_model_hindsight_exp_prior_exp_closeness"
)

colors_predictions <- c(
  pred_model_foil_prior_exp                      = "orange",
  pred_model_foil_closeness                      = "#77b300",
  pred_model_foil_hindsight_exp                  = "#990099",
  pred_model_hindsight_exp_prior_exp_closeness   = "#3d5c5c"
)

legend_prediction_labels <- c(
  pred_model_foil_prior_exp                      = "Prior Expectation",
  pred_model_foil_closeness                      = "Closeness",
  pred_model_foil_hindsight_exp                  = "Hindsight Expectation",
  pred_model_hindsight_exp_prior_exp_closeness   = "Hindsight Exp + Prior Exp + Closeness"
)

# 9. PLOT HELPERS --------------------------------------------------------

# Join CI table onto bar percentages keyed on (condition, context_id, option).
merge_pct_with_ci <- function(pct_one_condition, boot_ci) {
  pct_one_condition %>%
    dplyr::left_join(
      boot_ci %>% dplyr::mutate(option = as.character(option)),
      by = c("condition", "context_id", "option")
    )
}

# Single-condition descriptive bar plot for one scenario.
make_descriptive_plot <- function(d,
                                  cond_key,
                                  cond_title,
                                  scenario_label,
                                  fill_palette = cond_bar_color) {
  single_fill <- fill_palette[[cond_key]]

  d <- d %>%
    dplyr::mutate(
      context = factor(
        context_id,
        levels = c("c1", "c2", "c3"),
        labels = c("Context 1", "Context 2", "Context 3")
      ),
      option = factor(option, levels = CHOICE_LEVELS)
    )

  p <- ggplot2::ggplot(d, ggplot2::aes(x = option, y = percent)) +
    ggplot2::geom_col(fill = single_fill, width = 0.8) +
    ggplot2::facet_wrap(~context, nrow = 1) +
    ggplot2::labs(
      title = paste0(scenario_label, " - ", cond_title),
      x = "Option",
      y = "Percentage of Participants (%)"
    ) +
    ggplot2::theme_classic() +
    ggplot2::theme(
      legend.position  = "none",
      plot.title       = ggplot2::element_text(size = 14),
      axis.title       = ggplot2::element_text(size = 13),
      axis.text        = ggplot2::element_text(size = 12),
      strip.text       = ggplot2::element_text(size = 13),
      strip.background = ggplot2::element_blank()
    )

  if ("lo" %in% names(d) && "hi" %in% names(d) && any(!is.na(d$lo))) {
    p <- p + ggplot2::geom_linerange(
      ggplot2::aes(ymin = lo, ymax = hi),
      linewidth = 0.6,
      color     = "black",
      na.rm     = TRUE
    )
  }

  p
}

# Scatter plot used for the H1/H2/H3 regressions.
make_scatter_from_df <- function(df,
                                 xvar,
                                 xlabel,
                                 add_boot_linerange = FALSE,
                                 interval_fill      = scatter_interval_fill,
                                 pred_color         = scatter_pred_color) {
  base_size_val <- if (isTRUE(getOption("knitr.in.progress")) && knitr::is_html_output()) 14 else 28

  ggplot2::ggplot(df, ggplot2::aes(x = .data[[xvar]], y = foil_selection)) +
    ggplot2::geom_ribbon(
      ggplot2::aes(ymin = lo, ymax = hi, fill = "95% Credible Interval"),
      alpha = 0.25
    ) +
    ggplot2::geom_line(
      ggplot2::aes(y = pred, color = "Model Prediction"),
      linewidth = 2
    ) +
    { if (isTRUE(add_boot_linerange))
        ggplot2::geom_linerange(
          ggplot2::aes(x = .data[[xvar]], ymin = boot_lo, ymax = boot_hi),
          linewidth   = 1.1,
          alpha       = 0.8,
          show.legend = FALSE,
          na.rm       = TRUE
        )
      else NULL } +
    ggplot2::geom_point(size = 4, alpha = 0.85) +
    ggplot2::labs(x = xlabel, y = "Foil Selection (%)", fill = "", color = "") +
    ggplot2::coord_fixed(
      ratio  = 1,
      xlim   = c(0, 100),
      ylim   = c(0, 100),
      expand = FALSE
    ) +
    ggplot2::scale_x_continuous(expand = c(0, 0)) +
    ggplot2::scale_y_continuous(expand = c(0, 0)) +
    ggplot2::scale_fill_manual(values = interval_fill) +
    ggplot2::scale_color_manual(values = pred_color) +
    ggplot2::theme_classic(base_size = base_size_val) +
    ggplot2::theme(
      legend.position = "bottom",
      plot.margin     = ggplot2::margin(5, 5, 5, 5)
    )
}

# Build the per-vignette plot-ready data frame for a given brms regression.
# `base_data` should be `data_human_regression` (one row per scenario × context × factor_level).
# `boot_ci` should be the human bootstrap CI keyed on (vignette_id, option).
make_human_plot_df <- function(model_fit, base_data, boot_ci) {
  base_data %>%
    dplyr::mutate(
      vignette_id = paste0(scenario, "_", context),
      option      = factor_level_to_option(factor_level)
    ) %>%
    dplyr::left_join(boot_ci, by = c("vignette_id", "option")) %>%
    dplyr::bind_cols(as.data.frame(stats::fitted(model_fit, summary = TRUE))) %>%
    dplyr::rename(pred = Estimate, lo = Q2.5, hi = Q97.5)
}

# Add thin vertical separators between scenario groups in a faceted plot.
add_scenario_separators <- function(p, n_contexts = 3L, colour = "gray40", lwd = 1) {
  gt <- ggplot2::ggplotGrob(p)
  pl <- gt$layout

  panel_cols <- sort(unique(pl$l[grepl("^panel", pl$name)]))
  panel_t    <- min(pl$t[grepl("^panel", pl$name)])
  panel_b    <- max(pl$b[grepl("^panel", pl$name)])

  boundary_indices <- seq(n_contexts, length(panel_cols) - n_contexts, by = n_contexts)

  for (idx in boundary_indices) {
    bc      <- panel_cols[idx]
    next_pc <- panel_cols[idx + 1L]
    spacers <- setdiff(seq(bc + 1L, next_pc - 1L), panel_cols)
    mid_col <- if (length(spacers) > 0) spacers[ceiling(length(spacers) / 2)] else bc + 1L

    gt <- gtable::gtable_add_grob(
      gt,
      grobs = grid::segmentsGrob(
        x0 = grid::unit(0.5, "npc"), y0 = grid::unit(0, "npc"),
        x1 = grid::unit(0.5, "npc"), y1 = grid::unit(1, "npc"),
        gp = grid::gpar(col = colour, lwd = lwd)
      ),
      t = panel_t, b = panel_b,
      l = mid_col, r = mid_col,
      clip = "off",
      name = paste0("scen_sep_", idx)
    )
  }

  gt
}


# 10. MODEL-SUMMARY PRINTING HELPERS -------------------------------------

# Print summary() + bayes_R2() for one brmsfit, with a header.
print_brm_summary_with_R2 <- function(fit, label = NULL) {
  if (!is.null(label)) cat("\n# ", label, "\n", sep = "")
  print(summary(fit))
  print(brms::bayes_R2(fit))
  invisible(fit)
}

# Print the standard H1-H4 summary block (summary + bayes_R2 for each
# hypothesis, plus the two H4 hypothesis tests).
print_h_block <- function(h1, h2, h3, h4, label) {
  cat("\n========== ", label, " ==========\n", sep = "")
  print_brm_summary_with_R2(h1, "H1: Prior expectation")
  print_brm_summary_with_R2(h2, "H2: Closeness")
  print_brm_summary_with_R2(h3, "H3: Hindsight expectation")
  print_brm_summary_with_R2(h4, "H4: Multiple regression")
  cat("\n# H4 hypothesis tests\n")
  print(brms::hypothesis(h4, "hindsight_expectation > prior_expectation"))
  print(brms::hypothesis(h4, "hindsight_expectation > closeness"))
  invisible(NULL)
}

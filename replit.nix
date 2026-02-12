{ pkgs }: {
	deps = [
   pkgs.pandoc
   pkgs.rPackages.scales
   pkgs.rPackages.tidyr
   pkgs.rPackages.dplyr
   pkgs.rPackages.ggplot2
   pkgs.rPackages.jsonlite
   pkgs.rPackages.knitr
   pkgs.rPackages.rmarkdown
		pkgs.R
	];
}
{ pkgs }: {
	deps = [
   pkgs.texliveMedium
   pkgs.texliveSmall
   pkgs.zip
   pkgs.rPackages.openssl
   pkgs.rPackages.curl
   pkgs.pkg-config
   pkgs.openssl
   pkgs.curl
   pkgs.rPackages.htmltools
   pkgs.rPackages.DT
   pkgs.rPackages.shiny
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
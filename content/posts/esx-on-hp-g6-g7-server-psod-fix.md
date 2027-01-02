---
title: "ESX 6.5 and 6.7 on HPE G6/G7 server PSOD fix"
date: 2018-10-26
categories: ["VMware", "ESX"]
---

## Background

HP’s done it again. They’ve managed to break their custom ESX ISO on the G6 and G7 servers. I suspect it’s the same for G8.

![PSOD on HP G6/G7](/images/esx-psod.png)

If like me you found yourself perplexed by the PSOD (pink screen of death) after upgrading from ESX 6.0 to 6.5, keep on reading for the fix (skip to the bottom for the download link to an already fixed ISO).

## The issue

It seems the “hpe-smx-provider” driver version 6.5.0 from the ESX 6.5 ISO is causing the PSOD.

## The fix and the drawbacks

(Simply) Replace the driver with it’s older counterpart (version 6.0.0) and reinstall (see below for the procedure or check the “download link” section at the very end for an already fixed ISO). Unfortunately if you decide to create a custom ISO with the previous version of “hpe-smx-provider”, you will no longer be able to upgrade to any future ESX version and will need to do a full installation every time (thank you HP!). That being said, here is the procedure to customize the ISO:

## Customize your own HPE ESX ISO

1. Install PowerCLI from [here](https://my.vmware.comdetails?downloadGroup=PCLI650R1&productId=614). At the time of this writing, the latest version was 6.5.0R1.
2. Download both the ESX 6.5 and 6.0 offline bundles and save them to a convenient place (ex: C:\HP) — download from [this link](https://www.hpe.com/emea_europe/en/servers/hpe-esxi.html). To make it easier, rename them to something like HPE_ESX6.5.zip and HPE_ESX6.0.zip.
3. Open up PowerCLI and do the following: Add the 6.5 bundle

```powershell
cd C:\HP
Add-EsxSoftwareDepot -DepotUrl HPE_ESX6.5.zip
```

### check that the profile was loaded and the vendor is HPE

```powershell
Get-EsxImageProfile
```

### clone the profile (feel free to specify whatever you like for the “vendor” when prompted)

```powershell
New-EsxImageProfile -CloneProfile HPE-ESXi-6.5.0* -Name "HPE-ESX-6.5-CUST"
```

### double check the profile was indeed cloned

```powershell
Get-EsxImageProfile
```

### Remove the “hpe-smx-provider” driver from the clone

```powershell
Remove-EsxSoftwarePackage HPE-ESX-6.5-CUST hpe-smx-provider
```

### Add the 6.0 bundle

```powershell
Add-EsxSoftwareDepot -DepotUrl HPE_ESX6.0.zip
```

### check the profile

```powershell
Get-EsxImageProfile
```

### check driver versions from both bundles

```powershell
Get-EsxSoftwarePackage | findstr smx
```

### Add hpe-smx-provider version 6.00 to the custom profile

```powershell
add-esxsoftwarepackage -imageprofile HPE-ESX-6.5-CUST -softwarepackage "hpe-smx-provider 600.03.11.00.9-2768847"
```

### Export the profile to an ISO

```powershell
Export-EsxImageProfile -ImageProfile HPE-ESX-6.5-CUST -ExportToIso -filepath "HPE-ESX-6.5-CUST.iso"
```

## The results

![ESXi summary after fix](/images/esx-results.png)

## Download links

The following images have hpe-smx-provider version 600.03.11.00.9-2768847. Nothing else was changed. The 6.5.0d (build 5310538) is running on an HP Proliant DL380 G7 since March 2018 and was also tested on a DL380 G6 for a couple of months. For convenience, I’ve also built a 6.7.0 ISO and at the request of a reader, 6.7.0 Update1 from April of 2019:

- [VMware-ESXi-6.5.0-5310538-HPE-650.10.1.5.20-Oct2017_CUSTOM.iso](https://drive.google.com/open?id=1ybfPitHyULLdrLc8wxcwxwLVC_pyylWt)
- [VMware-ESXi-6.7.0-9484548-HPE-Gen9plus-670.10.3.5.6-Sep2018_CUSTOM.iso](https://drive.google.com/open?id=1WXPIvWLsDU_gw2J9jtvKbjkAJSMzxkQY)
- [VMware-ESXi-6.7.0-Update1-11675023-HPE-Gen9plus-670.U1.10.4.0.19-Apr2019_CUSTOM.iso](https://drive.google.com/file/d/13n9rJeL0QGrTvJiQzEA_muMsHwJ_9dvt/view?usp=sharing)

Enjoy!

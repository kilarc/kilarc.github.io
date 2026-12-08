---
title: "Beyond the Camera Lens: Three Hidden Costs of Image Surveillance"
permalink: /portfolio/2026/cw2/essay-3/
redirect_from:
  - /cw2/essay-3/
cw2_essay: 3
cw2_preview: >-
  Who can watch the recording, what can a face match tell us, and what can a street image reveal? Three cases show why surveillance needs limits after the image is captured.
cw2_keywords: [Image surveillance, Biometrics, Privacy]
preview_image: /images/cw2/essay-3-figure-1.png
preview_image_alt: "In the essay’s Naver Map example, a blurred area conceals the facility while the road and trees remain visible."
author_profile: true
cw2_media:
  - id: video
    label: "When map images cross borders"
    placement: inline
    youtube_id: dRaFTXzbIzg
    title: "KBS News on South Korea’s conditional approval of map data exports"
    caption: "Watch which details South Korea sought to protect when it allowed high-precision map data to be transferred."
    credit: "KBS News · Watch on YouTube"
    credit_url: https://www.youtube.com/watch?v=dRaFTXzbIzg
  - id: link
    label: "Related reading"
    placement: sidebar
    title: "Li et al. · What home security camera use can reveal"
    url: https://repository.hkust.edu.hk/ir/Record/1783.1-162075
---

[CW2 essays]({{ '/portfolio/2026/cw2/' | relative_url }})

*Jun Kyo Kim and Kilho Choi*

After a traffic accident, you might be glad that a camera recorded what happened. If the same camera records every time you leave your building, you might ask who can watch those recordings and what they can learn about you. You usually have little say in either decision when you are the person being filmed.

Image surveillance has a clear public-safety purpose. Its risks become easier to see once we follow the image after capture. Someone may gain access to the recording without permission. A system may try to identify a person and get it wrong. A service may publish images that show details of sensitive places. Each case calls for a different safeguard, and each begins with the same question: what was the image collected to do?

## Who can see a recording?

In 2021, security-camera vendor Verkada reported that unauthorized users had viewed camera images or video from 97 of its customers (Verkada, 2021). A camera installed to protect one building can become a privacy problem for many people when access is managed through a service that connects cameras across different organizations.

The content of a recording is only part of what can be exposed. Li et al. (2022) found that patterns of activity in a home camera service can reveal information about the way a household uses it. Repeated observations can give a viewer clues about ordinary routines even when no single moment seems especially private. Camera operators should limit who can view recordings, keep records of who accessed them, and set a retention period that fits the reason for collecting them.

## What does a face match actually prove?

Once a camera image is used to identify a person, a mistake can follow them beyond the recording. The U.S. Federal Trade Commission alleged that a facial recognition system used by the retailer Rite Aid produced false matches. Staff sometimes responded to alerts by following or confronting shoppers (Federal Trade Commission, 2023). Here the harm came when someone acted on a match as though it were a verified identification.

A face image can also be repurposed. Microsoft Threat Intelligence (2025) documented separate cases in which altered photographs and identity documents were used to create false professional identities. That report concerns job applications and does not establish that the source images came from surveillance cameras. It illustrates why access to identifiable images matters outside the setting in which an image was originally taken. Organizations that use facial recognition should establish a lawful purpose, restrict reuse, and require corroborating evidence before anyone acts on an apparent match.

## What can a street image still show?

Public street imagery raises a different issue. In February 2026, South Korea conditionally approved Google’s request to transfer detailed mapping data overseas. The terms placed limits on what could be transferred and required measures to protect sensitive information (Associated Press, 2026). A street-view service and a CCTV network serve different functions, but both require someone to decide what information is appropriate to share beyond the original collection setting.

<figure class="cw2-figure">
  <img src="{{ '/images/cw2/essay-3-figure-1.png' | relative_url }}" alt="Naver Map street imagery with a broad blurred area behind trees. The road and roadside fence remain visible." loading="lazy">
  <figcaption><strong>Figure 1.</strong> In this example, the blur obscures the facility, while the road and fence remain visible. <a href="https://map.naver.com/">Source: Naver Map, as reproduced in the original essay</a>.</figcaption>
</figure>

Look at where the blur stops in Figure 1. It protects the details behind the trees while leaving the street useful for navigation. The image is from Naver Map and illustrates the design choice. It is separate from the Google decision. For sensitive sites, the publication review has to consider the frame as a whole, including which details a viewer can still see after the main subject has been obscured.

{% include cw2-media.html id="video" %}

## Keep each use tied to a purpose

The safeguards in the diagram act at three different points. Access rules apply when someone opens a recording. Limits and independent evidence matter when someone uses a face image to make a decision about a person. A publication review happens before an image of a sensitive place goes online.

<figure class="cw2-figure">
  <img src="{{ '/images/cw2/essay-3-figure-2.png' | relative_url }}" alt="Three safeguards from the authors’ diagram: restrict access to recordings, limit and check biometric identification, and review imagery of sensitive places before release." width="500" height="345" loading="lazy">
  <figcaption><strong>Figure 2.</strong> The risk-and-safeguard diagram from the original essay links each risk to the decision where it can be reduced.</figcaption>
</figure>

The camera at the start of the essay can help explain a crash. To keep that benefit without inviting unrelated uses, the people responsible for the recording should be able to explain who needs to see it, why they need it and when their access ends. The same questions apply when a face match generates an alert or when a street image will be published for many people to see.

## References

<div class="cw2-references" markdown="1">

Associated Press. (2026, February 27). [South Korea allows Google to export map data after years of frustration over Google Maps](https://apnews.com/article/74d8c4d3e041a055f0bf1524ebdb9149).

Federal Trade Commission. (2023, December 19). [Rite Aid banned from using AI facial recognition after FTC says retailer deployed technology without reasonable safeguards](https://www.ftc.gov/news-events/news/press-releases/2023/12/rite-aid-banned-using-ai-facial-recognition-after-ftc-says-retailer-deployed-technology-without).

Li, J., Li, Z., Tyson, G., & Xie, G. (2022). [Characterising usage patterns and privacy risks of a home security camera service](https://repository.hkust.edu.hk/ir/Record/1783.1-162075). *IEEE Transactions on Mobile Computing, 21*(7), 2344–2357.

Microsoft Threat Intelligence. (2025, June 30). [Jasper Sleet: North Korean remote IT workers’ evolving tactics to infiltrate organizations](https://www.microsoft.com/en-us/security/blog/2025/06/30/jasper-sleet-north-korean-remote-it-workers-evolving-tactics-to-infiltrate-organizations/). *Microsoft Security Blog*.

Naver. (n.d.). [Naver Map](https://map.naver.com/).

Verkada. (2021, April 7). [March 9, 2021 security incident report](https://www.verkada.com/security-update/report/).

</div>

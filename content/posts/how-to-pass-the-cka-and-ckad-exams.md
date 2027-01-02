---
title: "How to pass the CKA and CKAD exam"
date: 2019-05-10
categories: ["Kubernetes"]
---

Last week, I passed the Certified Kubernetes Administrator (CKA) and Certified Kubernetes Application Developer (CKAD) exam. I had very little knowledge and experience with Kubernetes but after spending only 3 weeks preparing, I managed to successfully pass both exams.

Below, I will detail the process I took in going from zero to hero.

**1) Take an online course**

It goes without saying that if you have close to zero knowledge on the subject at hand, some guidance to kick things off doesn’t hurt. I can wholeheartedly recommend the LinuxAcademy [CKA](https://linuxacademy.com/cp/modules/view/id/327), [CKAD](https://linuxacademy.com/cp/modules/view/id/305) and [Kubernetes the Hard Way](https://linuxacademy.com/cp/modules/view/id/221) courses. I found them to be very well structured and well worth the money. Take your time and make sure you know the material well. Redo the hands-on labs until you can recite them by heart. The $49,99 you pay per month is more than enough to help you pass both exams.

**2) Take free practice exams**

Once you’re done with the courses and know them like the back of your hand, step outside of your comfort zone and challenge yourself further. I’ve managed to find a few other practice exams that helped me a lot.

There’s a short one from the [Kubernetes App Developer (CKAD)](https://matthewpalmer.net/kubernetes-app-developer/articles/ckad-practice-exam.html) course from matthewpalmer.net that has a challenge which I found to be quite interesting.

Another free resource I found was the last point of the the [Kubernetes certification course](https://kodekloud.com/courses/kubernetes-certification-course/lectures/6743699) over at kodekloud.com. It’s a medium sized exercise that will walk you through many different aspects of k8s. I really enjoyed this one so I can highly recommend it.

**3) Do free exercises**

Now we get to the sauce. I found [https://github.com/dgkanatsios/CKAD-exercises](https://github.com/dgkanatsios/CKAD-exercises) to be an amazing resource in checking your overall knowledge. They are very good exercises to go through, whether you are taking the CKA or the CKAD exam.

Additionally, [https://github.com/wiewioras/k8s-labs](https://github.com/wiewioras/k8s-labs) is one amazing piece of exercise that I recommend to everyone.

**4) Prep notes and tips**

See [https://github.com/twajr/ckad-prep-notes](https://github.com/twajr/ckad-prep-notes). Make sure to check the [kubectl commands](https://github.com/twajr/ckad-prep-notes#core-concepts) from the “core concepts”. They will save you a lot of time when creating resources and time is of the essence. With 24 questions and 3 hours for the CKA, that gives you 7.5 minutes per question. The CKAD is slightly more demanding with 19 questions and 2 hours, giving you an average of 6.3 minutes per question. Both exams are designed in such a way that you don’t have the luxury of spending time checking the docs; you really need to know what you’re doing.

**In summary**

- take a course
- do as many practice exams as you can
- do as many exercises as you can
- be VERY fast in creating resources
- know as much as possible about k8s

**Last words**:

Kubernetes is a new and cool technology. My take is that it will become the new cloud platform. It is without a shadow of a doubt, the most exciting technology I have seen in the last 10 years. I believe it will become a standard.

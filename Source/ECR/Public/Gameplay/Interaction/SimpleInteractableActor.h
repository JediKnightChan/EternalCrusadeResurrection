// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once
#include "Gameplay/Interaction/InteractionQuery.h"
#include "Gameplay/Interaction/IInteractableTarget.h"

#include "SimpleInteractableActor.generated.h"

// An actor that can provide interaction options
UCLASS()
class ASimpleInteractableActor : public AActor, public IInteractableTarget
{
	GENERATED_BODY()

public:
	ASimpleInteractableActor(const FObjectInitializer& ObjectInitializer = FObjectInitializer::Get());

	// Interactions

	/** Interaction options map */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, meta=(AllowPrivateAccess="true"))
	TMap<FName, FInteractionOption> InteractionOptionsMap;

	/** Blueprint implementable event to get interaction options */
	UFUNCTION(BlueprintImplementableEvent, BlueprintCallable)
	TArray<FInteractionOption> GetInteractionOptions(const FInteractionQuery InteractQuery);

	/** Blueprint native event to get interaction widget attach component */
	UFUNCTION(BlueprintNativeEvent, BlueprintPure)
	USceneComponent* ProvideInteractionWidgetAttachComponentOverride();
	
	//~IInteractableTarget interface
	virtual void GatherInteractionOptions(const FInteractionQuery& InteractQuery,
	                                      FInteractionOptionBuilder& OptionBuilder) override;
	virtual USceneComponent* GetInteractionWidgetAttachComponentOverride() override;
	virtual EHorizontalAlignment GetInteractionWidgetHorizontalAlignment() override;
	//~End of IInteractableTarget interface

private:
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, meta=(AllowPrivateAccess="true"))
	TEnumAsByte<EHorizontalAlignment> IndicatorAlignment = HAlign_Center;
};
